"""Local -83 batch 3 item 3: missingness of a paused start, through the frozen §4F analysis (Science criteria
item 7). CPU only; the analysis functions are Compute's (``b4f_analysis``), unchanged.

* every checkpoint refusal (batches 1-3) is a parent-level loss: the cut start needs unit treatment, i.e. a
  settlement that ``unit_stop_through_settlement`` recognises, which yields one all-missing record per cut
  start (four arm records, scope ``unit``) and drops arms completed before the cut;
* a settlement of status ``interrupted`` alone is the isolated-arm path (arms stay scorable): a pause
  refusal must never be settled that way (requirement R-M1);
* isolated worker OOM stays a charged failed_invalid run with no retry (item 2 A: no missingness);
* a missing K or P suppresses the primary; missing L or X omits only the affected reference contrasts;
* denominators are reported, with no replacement and no survivor-only conclusion.
"""
from __future__ import annotations

import json

import pytest

from r1.c3 import b4f_analysis as AN
from r1.c3 import b4f_roster as R
from r1.tests import test_local_83_checkpoint as TC

# Every CheckpointStop reason the -83 negative tests produce (batches 1-3) and the option-(b)/ownership refusals.
REFUSALS = {
    "duplicate_resume": "b1 test_duplicate_resume_refused",
    "terminal_stop": "b1 test_terminal_stop_never_overridden",
    "stale_identity": "b1 test_stale_identity_refused",
    "checkpoint_missing": "b1 interrupted write before rename",
    "ambiguous_partial_write": "b1 interrupted write after a valid checkpoint",
    "corrupt_checkpoint": "b1 test_corrupt_checkpoint_refused",
    "in_flight_loss": "b1 test_in_flight_loss_stops_and_is_not_rolled_back",
    "allowance_reset": "b1 test_dropping_limits_is_refused_as_allowance_reset",
    "not_a_boundary": "b1 boundary refusals; b3 option-(b) open send",
    "conflicting_owner": "b2 ownership fence / concurrent claim",
    "eviction_mid_decision": "b2 classify_eviction mid-decision",
    "deadline_reset_unprotected": "b3 B1 (no carried allowance: must refuse, see I7)",
    # add. 10 (Compute review M1-M7, N1): new fail-closed refusals, each a parent-level loss as well.
    "reconcile_incomplete": "add10 M1 reconcile_once with an unobserved key",
    "observation_incomplete": "add10 M2 classify_eviction with an unobserved field",
    "fence_unreconciled": "add10 M3 acquire after fence_out without a logged reconciliation",
    "executed_start_not_cancellable": "add10 M4 cancel of an executed or transferred start",
    "not_authority_host": "add10 M5 registry/admission used from a non-authority host",
    "allowance_nonfinite": "add10 M6 carry_allowances with a NaN/inf counter",
    "skip_refused": "add10 M7 NoReplayGuard skip past the next decision",
    "checkpoint_unpointed": "add10 N1 published checkpoint newer than CURRENT",
}


def _roster():
    return R.build_roster(n=14)


def _scales():
    return {task: 1.0 for task in AN.TASKS}


def _start_doc(row, arm_docs):
    return {"campaign_id": row["campaign_id"], "task": row["task"], "start_seed": row["start_seed"],
            "audit_seeds": list(row["audit_seeds"]), "attempt_id": row["campaign_id"] + "__a01", "arms": arm_docs}


def _settlement(start, *, status, unit_stop=None):
    ev = {"attempt_id": start["attempt_id"], "audit_start_sha256": AN.terminal_digest(start)}
    if unit_stop:
        ev["unit_stop"] = unit_stop
    if status == "interrupted":
        ev["interrupted"] = True
    return {"unit_id": start["campaign_id"], "status": status, "evidence": ev}


def _audits(roster, cut_id, cut_arms, settlement_kind, cause):
    starts, settlements = [], {}
    for row in roster["starts"]:
        if row["campaign_id"] == cut_id:
            # arms completed before the cut look COMPLETE in the audit record; the rest never ran
            arms = {a: ({"status": "COMPLETE", "audit_raw_gains": [0.01] * R.AUDIT_K} if a in cut_arms
                        else {"status": "MISSING", "missing_reason": "not_run_after_cut"}) for a in R.ARMS}
            start = _start_doc(row, arms)
            settlements[row["campaign_id"]] = (_settlement(start, status="stopped", unit_stop=cause)
                                               if settlement_kind == "unit_stop"
                                               else _settlement(start, status="interrupted"))
        else:
            start = _start_doc(row, {a: {"status": "MISSING", "missing_reason": "other_start_not_in_fixture",
                                         "missing_scope": "fixture"} for a in R.ARMS})
        starts.append(start)
    return {"schema": AN.AUDITS_SCHEMA, "starts": starts}, settlements


@pytest.mark.parametrize("reason", sorted(REFUSALS))
def test_every_refusal_gives_one_all_missing_unit_record_per_cut_start(reason):
    roster = _roster()
    row = sorted(roster["starts"], key=lambda r: r["order"])[0]
    order = list(row["arm_order"])
    audits, settlements = _audits(roster, row["campaign_id"], order[:2], "unit_stop", f"checkpoint_refused:{reason}")
    _values, meta = AN.validate_audits(audits, roster, _scales(), settlements=settlements)
    cut = [m for m in meta["missingness"]["records"] if m["campaign_id"] == row["campaign_id"]]
    assert sorted(m["arm"] for m in cut) == sorted(R.ARMS)
    assert all(m["scope"] == "unit" for m in cut), cut
    # R-M2 (first cause): with status 'stopped' the analysis reports the status, not the refusal reason; the
    # reason survives only in the settlement evidence. Without the status, the evidence reason is reported.
    assert all(m["cause"] == "unit_stop: settlement_status_stopped" for m in cut), cut
    assert settlements[row["campaign_id"]]["evidence"]["unit_stop"] == f"checkpoint_refused:{reason}"
    alt = dict(settlements[row["campaign_id"]], status="refused")
    assert AN.unit_stop_through_settlement(alt) == f"checkpoint_refused:{reason}"
    assert meta["missingness"]["primary_missing"] is True
    assert meta["missingness"]["no_replacement_or_retry"] is True


def test_interrupted_settlement_would_keep_arms_completed_before_the_cut():
    """R-M1: 'interrupted' is the isolated-arm settlement; it is not a unit stop, so a pause refusal settled
    that way would leave the cut start's earlier arms eligible (here they fail only for lack of seals)."""
    roster = _roster()
    row = sorted(roster["starts"], key=lambda r: r["order"])[0]
    order = list(row["arm_order"])
    audits, settlements = _audits(roster, row["campaign_id"], order[:2], "interrupted", None)
    assert AN.unit_stop_through_settlement(settlements[row["campaign_id"]]) is None
    _values, meta = AN.validate_audits(audits, roster, _scales(), settlements=settlements)
    cut = [m for m in meta["missingness"]["records"] if m["campaign_id"] == row["campaign_id"]]
    assert all(m["scope"] == "arm" for m in cut)
    assert {m["arm"] for m in cut if m["cause"] == "not_run_after_cut"} == set(order[2:])
    TC._record("b3_missingness_interrupted_hazard", {"cut_start": row["campaign_id"], "arm_order": order,
                                                     "records": cut})


def _values(roster, drop):
    vals = {}
    for row in roster["starts"]:
        for arm in R.ARMS:
            if (row["campaign_id"], arm) in drop:
                continue
            h = sum(map(ord, f"{row['campaign_id']}{arm}")) % 97
            vals[(row["task"], int(row["start_seed"]), arm)] = 0.01 * (h - 48) / 48.0 + (0.002 if arm == "K" else 0)
    return vals


@pytest.mark.parametrize("lost", [("K",), ("P",), ("L",), ("X",), ("K", "P", "L", "X")])
def test_primary_suppressed_for_missing_k_or_p_and_only_affected_contrasts_omitted(lost):
    roster = _roster()
    row = sorted(roster["starts"], key=lambda r: r["order"])[0]
    vals = _values(roster, {(row["campaign_id"], a) for a in lost})
    primary = AN._contrast(roster, vals, "K", "P", role="primary")
    refs = {f"{a}-{b}": AN._contrast(roster, vals, a, b, role="reference") for a, b in AN.REFERENCE_CONTRASTS}
    table = {"lost": list(lost), "primary": primary["status"],
             "primary_denominators": primary["paired_denominators"],
             "references": {k: (v["status"], v["paired_denominators"]["missing_pair_starts"]) for k, v in refs.items()}}
    TC._record(f"b3_missingness_contrasts_{''.join(lost)}", table)
    k_or_p = bool(set(lost) & {"K", "P"})
    assert (primary["status"] == "MISSING_ENDPOINT") == k_or_p
    assert primary["unconditional_comparison_supported"] is (not k_or_p)
    for (a, b), doc in zip(AN.REFERENCE_CONTRASTS, refs.values()):
        affected = a in lost or b in lost
        assert (doc["status"] == "MISSING_ENDPOINT") == affected, (a, b, doc["status"])
        assert doc["paired_denominators"]["planned_starts"] == len(roster["starts"])
        assert doc["paired_denominators"]["missing_pair_starts"] == (1 if affected else 0)
