"""§4F W1 compressed six-proof chain: the automated gate between proofs (compute/20261219-75 add. 146 item 2;
Science 20261220-4f-isolation-reassessment W1). INACTIVE: no launch path imports this module, nothing here
opens a transport, takes a lease or touches a card, and replacing the Coordinator's per-proof receipt by this
gate is a protocol change that needs Science and the owner.

The chain keeps the order 01c -> 02c -> 3b -> 4b -> 5b -> 6b, single-use identities, zero retries and the
existing failure escalation. Between two proofs ``gate`` admits the next proof only when EVERY condition the
ruling lists is resolved from the evidence passed in:

  durable PASS of the previous proof (receipt digest re-checked), attributed release (exactly one, by the
  containment settlement, on the bound card), idle verification after the release (fresh pinned probe, no
  process, context or foreign occupancy), completed settlement by F + 21, ledger reconciliation (charged
  exactly once, within R, remaining allowance for the next R), no stale lease, the device-mapping recheck
  (index, UUID, PCI, node), privileges, administrative exclusion effective through the window, no monitoring
  gap, and enough remaining window for the next R plus the gate and the hand-back.

Every unresolved condition is a refusal; any refusal blocks the next receipt (``admit`` False). A previous
FAIL is a chain STOP (no further proof, escalate), never a retry. Pure function of its inputs; no clock.
"""
from __future__ import annotations

import hashlib
from typing import Any, Mapping, Sequence

CHAIN = (("proof-01c-t95-injob", 95, 120), ("proof-02c-t95-external", 95, 120),
         ("proof-03b-t339-injob", 339, 364), ("proof-04b-t339-external", 339, 364),
         ("proof-05b-t501-injob", 501, 526), ("proof-06b-t501-external", 501, 526))
R_TOTAL_S = sum(r for _, _, r in CHAIN)            # 2,020 GPU-s of R allowance
T_TOTAL_S = sum(t for _, t, _ in CHAIN)            # 1,870 s useful
SETTLE_BY_S = 21.0                                 # durable settlement by F + 21
MAX_PROBE_AGE_S = 30.0                             # proposed: the idle probe is at most this old at the gate
MAX_MONITOR_GAP_S = 5.0                            # proposed: no occupancy-monitor gap above this since t0
MAPPING_KEYS = ("index", "uuid", "pci_bus_id", "device_node")


def window_s(*, entry_s: float, gate_s: float, hand_back_s: float) -> dict[str, Any]:
    """The guaranteed reservation window of the compressed chain (held time and window kept separate).
    Reservation billing is unverified, so the window is costed at its full guaranteed duration."""
    overhead = float(entry_s) + 5.0 * float(gate_s) + float(hand_back_s)
    window = R_TOTAL_S + overhead
    return {"held_R_allowance_gpu_s": R_TOTAL_S, "useful_s": T_TOTAL_S, "overhead_s": overhead,
            "window_s": window, "fits_1h": window <= 3600.0, "fits_2h": window <= 7200.0,
            "billed_at_full_window_gpu_s": window, "beyond_R_allowance_gpu_s": window - R_TOTAL_S}


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def gate(*, index: int, previous: Mapping[str, Any], receipt_bytes: bytes, releases: Sequence[Mapping[str, Any]],
         idle_probe: Mapping[str, Any], settlement: Mapping[str, Any] | None, ledger: Mapping[str, Any],
         mapping_now: Mapping[str, Any], bound: Mapping[str, Any], monitor_gaps_s: Sequence[float],
         exclusion_until: float | None, privileges_ok: bool, now: float, window_end: float,
         gate_s: float, hand_back_s: float, used_identities: Sequence[str], next_identity: str) -> dict[str, Any]:
    """Admit proof ``index`` (1..5) of ``CHAIN`` after proof ``index - 1``. Returns ``admit`` and every refusal."""
    refusals: list[str] = []
    stop = False
    if type(index) is not int or not 1 <= index < len(CHAIN):
        return {"admit": False, "chain_stop": True, "refusals": ["index_out_of_chain"]}
    prev_id, _, prev_R = CHAIN[index - 1]
    next_id, _, next_R = CHAIN[index]
    # order and single-use identities
    if previous.get("proof") != prev_id:
        refusals.append("previous_proof_out_of_order")
    if next_identity != next_id:
        refusals.append("next_identity_out_of_order")
    if next_identity in set(used_identities):
        refusals.append("identity_already_used")
    # durable PASS (a FAIL is a chain STOP: zero retries, existing escalation)
    verdict = previous.get("verdict") if isinstance(previous.get("verdict"), Mapping) else {}
    if verdict.get("pass") is not True:
        refusals.append("previous_not_pass")
        stop = True
    if not receipt_bytes or previous.get("receipt_sha256") != _sha(receipt_bytes):
        refusals.append("receipt_not_durable_or_digest_mismatch")
    F = previous.get("F")
    if not isinstance(F, (int, float)):
        refusals.append("previous_F_missing")
        F = None
    # attributed release: exactly one, by the containment settlement, on the bound card
    mine = [r for r in releases if r.get("unit_id") == previous.get("unit_id")]
    if len(mine) != 1:
        refusals.append("release_missing" if not mine else "duplicate_release_receipts")
    elif not (mine[0].get("released") is True and mine[0].get("by") == "containment_settlement"
              and mine[0].get("uuid") == bound.get("uuid")):
        refusals.append("release_not_attributed")
    release_at = mine[0].get("at") if len(mine) == 1 else None
    # completed settlement by F + 21 (a delayed or missing settlement blocks)
    if not settlement or settlement.get("settled") is not True:
        refusals.append("settlement_missing")
    elif F is not None and not (isinstance(settlement.get("at"), (int, float))
                                and settlement["at"] <= F + SETTLE_BY_S):
        refusals.append("settlement_delayed")
    # idle verification after the release, on the bound card, fresh, no foreign occupancy
    probe_at = idle_probe.get("observed_at")
    if not isinstance(probe_at, (int, float)) or release_at is None or probe_at <= release_at:
        refusals.append("idle_probe_not_after_release")
    elif now - probe_at > MAX_PROBE_AGE_S:
        refusals.append("idle_probe_stale")
    if idle_probe.get("uuid") != bound.get("uuid"):
        refusals.append("idle_probe_other_card")
    if idle_probe.get("processes") != 0 or idle_probe.get("contexts") != 0:
        refusals.append("card_not_idle")
    if idle_probe.get("foreign_processes"):
        refusals.append("foreign_occupancy")
    # ledger: reconciled, charged exactly once within R, allowance for the next R, no stale lease
    if ledger.get("reconciled") is not True:
        refusals.append("ledger_unreconciled")
    charges = [c for c in ledger.get("charges") or [] if c.get("unit_id") == previous.get("unit_id")]
    if len(charges) != 1:
        refusals.append("charge_not_exactly_once")
    elif not (isinstance(charges[0].get("card_seconds"), (int, float)) and 0 <= charges[0]["card_seconds"] <= prev_R):
        refusals.append("charge_above_R")
    if not (isinstance(ledger.get("remaining_gpu_s"), (int, float)) and ledger["remaining_gpu_s"] >= next_R):
        refusals.append("insufficient_allowance")
    if ledger.get("active_leases"):
        refusals.append("stale_lease")
    # device mapping, privileges, exclusion, monitoring
    if any(mapping_now.get(k) != bound.get(k) for k in MAPPING_KEYS):
        refusals.append("device_mapping_changed")
    if privileges_ok is not True:
        refusals.append("privileges_changed")
    if not isinstance(exclusion_until, (int, float)) or exclusion_until < window_end:
        refusals.append("exclusion_not_effective_through_window")
    if not monitor_gaps_s or max(float(g) for g in monitor_gaps_s) > MAX_MONITOR_GAP_S:
        refusals.append("monitoring_gap")
    # remaining window: the next R, its gate and the final hand-back
    if window_end - now < next_R + float(gate_s) + float(hand_back_s):
        refusals.append("insufficient_remaining_time")
    return {"admit": not refusals, "chain_stop": stop, "refusals": refusals,
            "previous": prev_id, "next": next_id, "next_R_s": next_R}
