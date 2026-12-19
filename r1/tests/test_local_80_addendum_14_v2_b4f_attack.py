"""Local/20261219-80 addendum 14 v2 adversarial tests for the §4F endpoint repairs at 58b8a6fd7.

Versioned copy of addendum 14: authentication now requires the external runner
settlement/start seals. Old file unchanged.

Synthetic CPU-only tests: no launch, GPU, lease, real campaign, model call, data
read or protected read.  They target the compute -75 addendum 48 repairs:
KEPT non-finite/missing rejection, zero-keep final equality, invalid non-cap
STOP exclusion and sealed terminal authentication.
"""
from __future__ import annotations

import copy
import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest

from r1.c3 import b4f_analysis as BA
from r1.c3 import b4f_executor as E
from r1.c3 import b4f_pins as P
from r1.c3 import b4f_roster as R

REPO = Path(__file__).resolve().parents[2]
CONSTANTS_REL = "docs/r1/reports/d3_g2_20261127/d3_constants.json"
ARMS = ("K", "P", "L", "X")


def _terminal(unit_id: str, arm: str, attempt_id: str, snapshot_hash: str, **overrides: Any) -> dict:
    term = {
        "schema": "paperb_b4f_arm_terminal/v1",
        "status": "COMPLETE",
        "retry_allowed": False,
        "retry_attempted": False,
        "stop_class": None,
        "error": None,
        "private_error_path": None,
        "campaign_id": f"b4f:{arm}:{unit_id}",
        "unit_id": unit_id,
        "attempt_id": attempt_id,
        "arm": arm,
        "arm_index": 0,
        "task": "digits_mlp",
        "start_seed": 11300001,
        "audit_seeds": list(range(11400001, 11400011)),
        "roster_arm_order": list(ARMS),
        "campaign_dir": "/synthetic",
        "chunk_dir": "/synthetic",
        "search_root": "/synthetic",
        "final_snapshot": "/synthetic/final.json",
        "final_snapshot_sha256": snapshot_hash,
        "ledger_sha256": "c" * 64,
        "early_final_error": None,
        "metric_name": "val_score",
        "routing": {},
        "limits": None,
        "divergent_runs": 0,
        "history_entries": 0,
        "history_sha256": "b" * 64,
        "cap_stop": True,
        "sidecar_calls_attempted": 0,
        "fallback_calls": 0,
        "non_context_overflow_errors": 0,
        "proposer_errors": 0,
        "fallback_rule": {"action": "continue", "endpoint_status": "OK"},
        "endpoint_status": "OK",
        "search_semantics": "synthetic",
        "completed_utc": "2026-12-19T00:00:00Z",
        "binding": {},
        "ended_on": "worker_runs",
    }
    term.update(overrides)
    return term


def _arm_doc(unit_id: str, arm: str, attempt_id: str, snapshot_hash: str,
             gains: list[float], **overrides: Any) -> dict:
    term = _terminal(unit_id, arm, attempt_id, snapshot_hash, **overrides)
    return {
        "status": "COMPLETE",
        "cap_stop": term["cap_stop"],
        "search_status": term["status"],
        "search_terminal": term,
        "search_terminal_sha256": BA.terminal_digest(term),
        "final_snapshot": term["final_snapshot"],
        "final_snapshot_sha256": snapshot_hash,
        "final_config_sha256": "d" * 64,
        "divergent_runs": 0,
        "audit_raw_gains": gains,
    }


def _audits_doc(roster: dict) -> dict:
    starts = []
    for index, row in enumerate(roster["starts"]):
        cid = row["campaign_id"]
        attempt_id = f"{cid}__a01"
        j = index % roster["starts_per_task"]
        task_offset = 0.01 * R.TASKS.index(row["task"])
        arms = {}
        for arm in ARMS:
            snapshot_hash = hashlib.sha256(f"{cid}:{arm}:{index}".encode()).hexdigest()
            base = {"K": 0.5, "P": 0.0, "L": -0.2, "X": -0.3}[arm]
            slope = {"K": 0.03, "P": 0.01, "L": 0.02, "X": 0.015}[arm]
            base = base + task_offset + slope * j
            gains = [base + 0.001 * k for k in range(10)]
            arms[arm] = _arm_doc(cid, arm, attempt_id, snapshot_hash, gains)
        starts.append({
            "attempt_id": attempt_id,
            "campaign_id": cid,
            "task": row["task"],
            "start_seed": row["start_seed"],
            "audit_seeds": row["audit_seeds"],
            "arms": arms,
        })
    return {"schema": BA.AUDITS_SCHEMA, "starts": starts}


def _settlements(audits):
    return {s["campaign_id"]: dict(unit_id=s["campaign_id"], evidence=dict(
        attempt_id=s["attempt_id"],
        audit_start_sha256=BA.terminal_digest(s),
        terminal_seals={a: d.get("search_terminal_sha256")
                        for a, d in s["arms"].items()}))
        for s in audits["starts"]}


def _scales():
    return R.load_task_scales(REPO / CONSTANTS_REL)


def _scoring():
    return copy.deepcopy(P.FROZEN_SCORING_CONFIG)


def test_authenticated_endpoint_matrix_and_invalid_stop_exclusion():
    roster = R.build_roster(14)
    audits = _audits_doc(roster)
    scales = _scales()
    valid = BA.analyze(audits, roster, _scoring(), scales, settlements=_settlements(audits))
    assert valid["status"] == "OK"
    assert valid["primary_contrast"]["estimable"] is True
    assert valid["missingness"]["total_missing_endpoints"] == 0

    first = audits["starts"][0]
    cid, attempt_id = first["campaign_id"], first["attempt_id"]
    snapshot_hash = first["arms"]["K"]["final_snapshot_sha256"]
    good = first["arms"]["K"]
    settlement = _settlements(audits)[cid]

    # Without the independent runner settlement (or with a wrong one), the
    # self-consistent document digest alone authenticates nothing.
    assert not BA.authenticated_endpoint(good, cid, "K", attempt_id)
    bad_settlements = [
        None, {}, {"unit_id": cid, "evidence": {}},
        {"unit_id": cid, "evidence": dict(settlement["evidence"], attempt_id="other")},
        {"unit_id": cid, "evidence": dict(settlement["evidence"], audit_start_sha256="0" * 64)},
        {"unit_id": cid, "evidence": dict(settlement["evidence"], terminal_seals={"K": "0" * 64})},
        {"unit_id": "other", "evidence": settlement["evidence"]},
    ]
    for bad in bad_settlements:
        assert not BA.authenticated_endpoint(
            good, cid, "K", attempt_id, start=first, settlement=bad), bad

    # Non-cap STOP with an early final and audit gains present is excluded,
    # even when a seal matching the malformed document is supplied.
    bad_cases = [
        dict(status="STOP", ended_on="stop", cap_stop=False, stop_class="limit_hit",
             early_final_error="synthetic early final"),
        dict(status="STOP", ended_on="worker_runs", cap_stop=True,
             stop_class="fallback_stop"),
        dict(status="STOP", ended_on="llm_call_cap", cap_stop=True,
             stop_class="limit_hit"),
        dict(status="INFRASTRUCTURE_STOP", ended_on="worker_runs", cap_stop=True,
             stop_class="service_lost"),
        dict(status="COMPLETE", early_final_error="synthetic early final write error"),
        dict(status="COMPLETE", endpoint_status="MISSING"),
        dict(status="COMPLETE", ended_on="error", cap_stop=True),
        dict(status="COMPLETE", ended_on="no_fundable_candidate", cap_stop=True),
        dict(status="COMPLETE", ended_on="", cap_stop=True),
        dict(status="COMPLETE", ended_on=None, cap_stop=True),
        dict(status="COMPLETE", ended_on="worker_runs", cap_stop=False),
    ]
    for overrides in bad_cases:
        term = _terminal(cid, "K", attempt_id, snapshot_hash, **overrides)
        assert not BA.eligible_terminal(term, cid, "K", attempt_id, snapshot_hash), overrides
        doc = dict(good, cap_stop=term["cap_stop"], search_status=term["status"],
                   search_terminal=term, search_terminal_sha256=BA.terminal_digest(term))
        assert not BA.authenticated_endpoint(
            doc, cid, "K", attempt_id, start=first, settlement=settlement), overrides
        # The endpoint is excluded even when early-final audit gains exist.
        mutated = copy.deepcopy(audits)
        mutated["starts"][0]["arms"]["K"] = doc
        mutated_settlements = _settlements(mutated)
        assert not BA.authenticated_endpoint(
            doc, cid, "K", attempt_id, start=mutated["starts"][0],
            settlement=mutated_settlements[cid]), overrides
        out = BA.analyze(mutated, roster, _scoring(), scales,
                         settlements=mutated_settlements)
        assert out["status"] == "MISSING_PRIMARY"
        assert out["missingness"]["by_arm"]["K"] == 1
        assert out["primary_contrast"]["status"] == "MISSING_ENDPOINT"
        assert out["primary_contrast"]["estimable"] is False

    # Legitimate cap stops remain admissible, with external seals.
    for ended, status, stop_class in (
            ("worker_runs", "COMPLETE", None),
            ("llm_call_cap", "COMPLETE", None),
            ("worker_runs", "STOP", "worker_runs"),
            ("llm_call_cap", "STOP", "llm_call_cap")):
        term = _terminal(cid, "K", attempt_id, snapshot_hash, ended_on=ended,
                         status=status, stop_class=stop_class, cap_stop=True)
        assert BA.eligible_terminal(term, cid, "K", attempt_id, snapshot_hash)
        doc = dict(good, cap_stop=True, search_status=status,
                   search_terminal=term,
                   search_terminal_sha256=BA.terminal_digest(term))
        mutated = copy.deepcopy(audits)
        mutated["starts"][0]["arms"]["K"] = doc
        seals = _settlements(mutated)
        assert BA.authenticated_endpoint(
            doc, cid, "K", attempt_id, start=mutated["starts"][0], settlement=seals[cid])

    # A mismatched document search_status, cap_stop or digest is refused.
    term = dict(good["search_terminal"])
    for bad_doc in (
            dict(good, search_status="STOP"),
            dict(good, cap_stop=False),
            dict(good, search_terminal_sha256="0" * 64),
            dict(good, search_terminal=dict(term, divergent_runs=1))):
        assert not BA.authenticated_endpoint(
            bad_doc, cid, "K", attempt_id, start=first, settlement=settlement)


def test_complete_terminal_with_noncap_ended_on_is_not_a_valid_endpoint():
    """A COMPLETE terminal may only end on worker_runs or llm_call_cap with cap_stop true."""
    unit_id, attempt_id = "digits_mlp__s11300001", "digits_mlp__s11300001__a01"
    snapshot_hash = "e" * 64
    for ended in ("error", "no_fundable_candidate", "other", "stop", "", None):
        for cap_stop in (False, True):
            term = _terminal(unit_id, "K", attempt_id, snapshot_hash,
                             status="COMPLETE", ended_on=ended, cap_stop=cap_stop)
            assert not BA.eligible_terminal(term, unit_id, "K", attempt_id,
                                            snapshot_hash), (ended, cap_stop)


def test_self_consistent_fabricated_terminal_is_not_authenticated():
    """Analysis must not accept a fabricated terminal from its own digest alone."""
    roster = R.build_roster(14)
    audits = _audits_doc(roster)
    first = audits["starts"][0]
    cid, attempt_id = first["campaign_id"], first["attempt_id"]
    original_settlement = _settlements(audits)[cid]
    fabricated = _terminal(
        cid, "K", attempt_id, "f" * 64,
        campaign_dir="/never-produced", chunk_dir="/never-produced",
        search_root="/never-produced", final_snapshot="/never-produced/final.json",
        search_semantics="fabricated after the run",
    )
    doc = dict(first["arms"]["K"], search_terminal=fabricated,
               search_terminal_sha256=BA.terminal_digest(fabricated),
               final_snapshot_sha256="f" * 64,
               final_snapshot="/never-produced/final.json")
    assert not BA.authenticated_endpoint(doc, cid, "K", attempt_id)
    assert not BA.authenticated_endpoint(
        doc, cid, "K", attempt_id, start=first, settlement=original_settlement)
    mutated = copy.deepcopy(audits)
    mutated["starts"][0]["arms"]["K"] = doc
    out = BA.analyze(mutated, roster, _scoring(), _scales(),
                     settlements=_settlements(audits))
    assert out["status"] == "MISSING_PRIMARY"
    assert out["missingness"]["by_arm"]["K"] == 1


def test_kept_missing_or_nonfinite_metric_rejected_at_extraction_and_snapshot(tmp_path):
    path = tmp_path / "ledger.jsonl"
    bad_rows = [
        {"decision": "kept", "parsed_metrics": {}},
        {"decision": "keep", "parsed_metrics": {"val_score": float("nan")}},
        {"decision": "kept", "parsed_metrics": {"val_score": float("inf")}},
        {"decision": "KEPT", "parsed_metrics": {"val_score": float("-inf")}},
        {"decision": "kept", "parsed_metrics": {"val_score": True}},
        {"decision": "kept", "parsed_metrics": {"val_score": "0.5"}},
        {"decision": "kept", "parsed_metrics": None},
    ]
    for row in bad_rows:
        path.write_text(json.dumps(row) + "\n", encoding="utf-8")
        with pytest.raises(E.B4FExecutorError, match="KEPT"):
            E._arm_terminal_entries(path, campaign_id="b4f:K:u",
                                    attempt_id="u__a01", metric_name="val_score")

    # A non-kept non-finite row stays divergent, never a valid value.
    path.write_text(json.dumps({"decision": "discarded",
                                "parsed_metrics": {"val_score": float("inf")}}) + "\n",
                    encoding="utf-8")
    entries = E._arm_terminal_entries(path, campaign_id="b4f:K:u",
                                      attempt_id="u__a01", metric_name="val_score")
    assert entries[0]["final_outcome"] == {"kind": "divergent"}

    for kept_entry in (
            {"decision": "kept"},
            {"decision": "kept", "final_outcome": {"kind": "divergent"}},
            {"decision": "kept", "final_outcome": {"kind": "ok", "value": float("nan")}},
            {"decision": "keep", "final_outcome": {"kind": "ok", "value": True}}):
        with pytest.raises(E.B4FExecutorError, match="KEPT"):
            E._validate_final({}, [kept_entry])

    # Zero keeps: the final file map must equal the shared start byte for byte.
    good_zero = {"start_config": {"train.py": "start", "data.bin": {"binary": True,
                                                                    "bytes": 4,
                                                                    "sha256": "a" * 64}},
                 "incumbent_config": {"train.py": "start", "data.bin": {"binary": True,
                                                                        "bytes": 4,
                                                                        "sha256": "a" * 64}},
                 "last_kept_trial_index": None}
    E._validate_final(good_zero, [])
    for bad_zero in (
            {"start_config": {"train.py": "start"},
             "incumbent_config": {"train.py": "changed"}, "last_kept_trial_index": None},
            {"start_config": {"train.py": "start"},
             "incumbent_config": {"train.py": "start", "extra.py": "x"},
             "last_kept_trial_index": None},
            {"start_config": {"train.py": "start"},
             "incumbent_config": {}, "last_kept_trial_index": None},
            {"start_config": {"train.py": "start"},
             "incumbent_config": {"train.py": "start"}, "last_kept_trial_index": 0},
            {"start_config": {}, "incumbent_config": {}, "last_kept_trial_index": None},
            {"incumbent_config": {"train.py": "start"}, "last_kept_trial_index": None},
    ):
        with pytest.raises(E.B4FExecutorError, match="zero-keep"):
            E._validate_final(bad_zero, [])


@dataclass
class _Result:
    success: bool = True
    parsed_metrics: Any = None
    failure_message: str = ""
    extra: dict = field(default_factory=dict)


def test_worker_boundary_rejects_missing_and_nonfinite_executed_metric():
    for metrics in ({}, None, {"val_score": float("nan")}, {"val_score": float("inf")},
                    {"val_score": float("-inf")}, {"val_score": True},
                    {"val_score": "0.5"}):
        result = E._checked_worker_result(_Result(True, metrics), "val_score")
        assert result.success is False
        assert result.parsed_metrics == {}
        assert result.extra.get("failure_category") == "metric_missing"
        assert E._finite_metric(result.parsed_metrics.get("val_score")) is False
    good = E._checked_worker_result(_Result(True, {"val_score": 0.75}), "val_score")
    assert good.success is True and good.parsed_metrics == {"val_score": 0.75}
    failed = _Result(False, {"val_score": 0.75}, "already failed")
    assert E._checked_worker_result(failed, "val_score") is failed
