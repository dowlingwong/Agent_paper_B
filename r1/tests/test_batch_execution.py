"""Synthetic policy and crash tests for the shared batch protocol."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

from r1.batch import policy as B


def _manifest_data(*, n=5, size=2, stage_type="b_t0_live_ablation", paired=False, empty=False, paper="B",
                   boundaries=None, same_task=False):
    roots = []
    for i in range(n):
        seed = 100 + i
        children = [
            {"arm": arm, "cap": 20, "action": "keep", "repeat": 0, "seed": seed}
            for arm in ("full", "static")
        ]
        if empty:
            children.append({"arm": "reference", "cap": 1, "action": "reference", "repeat": 0, "seed": seed})
        roots.append({
            "root_id": f"root-{i}", "task": "task-0" if same_task else f"task-{i // 2}", "seeds": [seed],
            "arms": ["full", "static", "reference"] if empty else ["full", "static"],
            "budgets": {"worker_runs": 20, "manager_calls": 80,
                        "device_seconds": 10.0, "cpu_seconds": 10.0, "tokens": 0,
                        "reserved_charge": 10.0, "currency": "CNY"},
            "audit_policy": {"required": True, "paired": paired, "fresh_seeds": 10,
                             "empty_allowed": empty},
            "children": children,
        })
    data = {
        "schema": B.MANIFEST_SCHEMA, "stage_id": "synthetic-stage", "stage_digest": "0" * 64,
        "scope": {"paper": paper, "stage_type": stage_type,
                  "approved_note_path": "docs/r1/authorizations/synthetic.md",
                  "approved_note_sha256": "a" * 64, "authorization_row": "R1-SYNTHETIC"},
        "roles": {"coordinator": "synthetic", "compute": "synthetic", "local": "synthetic"},
        "pins": {"paper_commit": "b" * 40, "harness_commit": "c" * 40,
                 "environment_sha256": "d" * 64, "launcher_sha256": "e" * 64},
        "roots": roots,
        "batch": {"size": size, "boundaries": ["task"] if boundaries is None else boundaries,
                  "concurrency": min(2, size)},
        "retry": {"permission": "one_infrastructure_retry",
                  "allowlist": ["infrastructure_node", "infrastructure_lost_ack"], "max_attempts": 2,
                  "distinct_root_streak": 2},
        "stop_conditions": ["scope_mismatch", "unknown_billing", "two_root_infra_streak"],
        "terminal_statuses": sorted(B.TERMINAL_STATUSES),
        "accounting": {"formulas": {"worker_runs": "sum(worker_runs)",
                                     "manager_calls": "sum(manager_calls)"},
                       "caps": {"worker_runs": 1000, "manager_calls": 4000}},
    }
    data["stage_digest"] = B.manifest_digest(data)
    return data


def _manifest(**kwargs):
    return B.parse_manifest(_manifest_data(**kwargs))


def _receipt(manifest, root_id, *, attempt=1, status="complete", **overrides):
    root = manifest.root(root_id)
    if status == "empty":
        children = [copy.deepcopy(child) for child in root["children"]
                    if child["arm"] == "reference" or child["action"] == "reference"]
    else:
        children = [] if status in {"infrastructure_stop", "policy_stop"} else copy.deepcopy(root["children"])
    run_ids = [] if status in {"empty", "infrastructure_stop", "policy_stop"} else \
        [f"{root_id}-run-{i}" for i in range(len(children))]
    paired = root["audit_policy"]["paired"] and status in {"complete", "scientific_failure"}
    audit_seeds = [] if status == "empty" else list(range(1000, 1000 + root["audit_policy"]["fresh_seeds"]))
    value = {
        "schema": B.RECEIPT_SCHEMA, "stage_digest": manifest.stage_digest,
        "task": root["task"], "root_id": root_id, "attempt": attempt, "status": status,
        "children": children, "pins": dict(manifest.data["pins"]),
        "start_hash": "1" * 64, "restore_hash": "2" * 64,
        "run_ids": run_ids,
        "job_ids": [] if status in {"empty", "infrastructure_stop", "policy_stop"} else
        [f"{root_id}-job-{i}" for i in range(len(children))],
        "owner": B.stage_owner(manifest),
        "seed_sets": [[child["seed"], *audit_seeds] for child in children],
        "order": [B.child_key(child) for child in children],
        "aa": {"passed": True, "pairs": [{"restore_hash": "3" * 64,
                                           "reference_hash": "3" * 64, "passed": True}]} if paired else None,
        "terminal_marker": "sealed",
        "checksums": {B.child_key(child): "4" * 64 for child in children},
        "resources": {"worker_runs": len(run_ids), "manager_calls": len(children) if run_ids else 0,
                      "device_seconds": 1.0 if run_ids else 0.0,
                      "cpu_seconds": 1.0 if run_ids else 0.0, "tokens": 0},
        "charges": {"reserved": root["budgets"]["reserved_charge"],
                    "actual": 1.0 if run_ids else 0.0, "currency": root["budgets"]["currency"]},
        "missingness": [{"code": "empty_root", "child": None, "detail": "no eligible point"}]
        if status == "empty" else
        [{"code": "resolved", "child": B.child_key(child), "detail": "child not started; reconciled"}
         for child in root["children"]]
        if status in {"infrastructure_stop", "policy_stop"} else [],
        "failure_cause": "infrastructure_node" if status == "infrastructure_stop" else
        "policy_stop" if status == "policy_stop" else None,
        "charges_reconciled": True,
    }
    value.update(overrides)
    return value


def _recon():
    return {"jobs": [], "leases": [], "billing": [], "artifacts": []}


def _record(manifest, ledger, root_id, **kwargs):
    ledger.reserve(manifest, root_id, attempt=kwargs.get("attempt", 1))
    receipt = _receipt(manifest, root_id, **kwargs)
    ledger.record_receipt(manifest, receipt)
    return receipt


def test_manifest_orders_batches_and_short_tail():
    manifest = _manifest(n=5, size=2)
    assert [len(batch) for batch in manifest.batches()] == [2, 2, 1]
    assert manifest.batch(3) == ["root-4"]


@pytest.mark.parametrize("stage", [
    "test_release", "one_write_export", "one_read_export", "gate", "c1_formal_read",
    "c1_chain_rebind", "blinded_scoring", "scoring", "analysis", "publication",
    "arms_freeze", "model_freeze", "d3c_engineering_smoke",
    "release", "C1", "blind-score", "D.3c-smoke", "one-write", "one-read",
])
def test_one_shot_stages_are_refused(stage):
    with pytest.raises(B.BatchStop, match="excluded"):
        _manifest(stage_type=stage)


@pytest.mark.parametrize("field", [
    "stage_id", "approved_note_path", "authorization_row", "root_id", "task", "arm", "action",
])
def test_one_shot_paths_and_identifiers_are_refused(field):
    data = _manifest_data(n=1, size=1)
    if field == "approved_note_path":
        data["scope"][field] = "docs/r1/authorizations/gate_read.md"
    elif field == "authorization_row":
        data["scope"][field] = "R1-C1-FORMAL-READ"
    elif field == "root_id":
        data["roots"][0][field] = "release-root"
    elif field == "task":
        data["roots"][0][field] = "gate-task"
    elif field == "arm":
        data["roots"][0]["arms"][0] = "analysis"
        data["roots"][0]["children"][0]["arm"] = "analysis"
    elif field == "action":
        data["roots"][0]["children"][0]["action"] = "scoring"
    else:
        data[field] = "gate-read"
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="excluded"):
        B.parse_manifest(data)


@pytest.mark.parametrize("stage_type", [
    "c_q2_digits_e2_gate", "formal_read_extra", "scoring_pipeline", "analysis_helpers",
    "release_candidate", "c1_formal_read_extra", "C-1 formal read",
    "gateRead", "preregisteredGate", "releaseCandidate", "scoringPipeline", "analysisHelpers",
    "publicationReady", "sealedInput", "unblindResults", "c1chainrebind", "d3cengineeringsmoke",
    "gateread", "preregisteredgate", "blindscore", "releasecandidate", "scoringpipeline",
    "analysishelpers", "publicationready", "sealedinput", "unblindresults",
])
def test_one_shot_stage_type_prefix_suffix_and_punctuation_bypasses_are_refused(stage_type):
    data = _manifest_data(n=1, size=1)
    data["scope"]["stage_type"] = stage_type
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="excluded"):
        B.parse_manifest(data)


@pytest.mark.parametrize("field,value", [
    ("stage_id", "C.1"), ("stage_id", "D.3c-smoke"), ("stage_id", "one_write_export_extra"),
    ("stage_id", "arms_freeze_v2"), ("stage_id", "model_freeze_v2"), ("stage_id", "one_read_export_extra"),
    ("stage_id", "gateRead"), ("stage_id", "c1chainrebind"), ("stage_id", "d3cengineeringsmoke"),
    ("stage_id", "gateread"), ("stage_id", "releasecandidate"), ("stage_id", "GATERead"),
    ("root_id", "C.1"), ("root_id", "D.3c-smoke"), ("root_id", "preregisteredGate"),
    ("root_id", "blindscore"),
])
def test_one_shot_identifier_prefix_suffix_and_punctuation_bypasses_are_refused(field, value):
    data = _manifest_data(n=1, size=1)
    if field == "root_id":
        data["roots"][0][field] = value
    else:
        data[field] = value
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="excluded"):
        B.parse_manifest(data)


@pytest.mark.parametrize("mutation", ["digest", "duplicate_root", "concurrency", "child_seed"])
def test_manifest_refuses_invalid_policy(mutation):
    data = _manifest_data()
    if mutation == "digest":
        data["stage_digest"] = "f" * 64
    elif mutation == "duplicate_root":
        data["roots"].append(copy.deepcopy(data["roots"][0]))
    elif mutation == "concurrency":
        data["batch"]["concurrency"] = 3
    else:
        data["roots"][0]["children"][0]["seed"] = 999
    if mutation != "digest":
        data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop):
        B.parse_manifest(data)


@pytest.mark.parametrize("reason", ["operator_error", "refused_invocation"])
def test_operator_and_refusal_errors_cannot_be_retry_allowlisted(reason):
    data = _manifest_data(n=1, size=1)
    data["retry"]["allowlist"] = [reason]
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="ineligible"):
        B.parse_manifest(data)


def test_retry_max_attempts_rejects_boolean():
    data = _manifest_data(n=1, size=1)
    data["retry"]["max_attempts"] = True
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="must be 1 or 2"):
        B.parse_manifest(data)


def test_concurrency_cannot_exceed_batch_size():
    data = _manifest_data(n=1, size=1)
    data["batch"]["concurrency"] = 2
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="cannot exceed batch.size"):
        B.parse_manifest(data)


def test_mixed_accounting_currencies_are_refused():
    data = _manifest_data(n=2, size=2)
    data["roots"][1]["budgets"]["currency"] = "USD"
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="one accounting currency"):
        B.parse_manifest(data)


def test_task_boundary_is_mandatory_even_for_a_single_size_batch():
    data = _manifest_data(n=2, size=2)
    data["batch"]["boundaries"] = []
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="must include task"):
        B.parse_manifest(data)


def test_reservations_are_shared_across_checkouts_and_receipts_replay(tmp_path):
    manifest = _manifest()
    path = tmp_path / "ledger.jsonl"
    first, second = B.BatchLedger(path), B.BatchLedger(path)
    first.reserve(manifest, "root-0")
    assert ("root-0", 1) in {(key[2], key[3]) for key in second.snapshot()["intents"]}
    receipt = _receipt(manifest, "root-0")
    assert first.record_receipt(manifest, receipt) is True
    before = path.read_bytes()
    assert second.record_receipt(manifest, receipt) is False
    assert path.read_bytes() == before
    conflict = copy.deepcopy(receipt)
    conflict["checksums"][B.child_key(conflict["children"][0])] = "f" * 64
    with pytest.raises(B.BatchConflict):
        second.record_receipt(manifest, conflict)
    assert second.snapshot()["halts"]


def test_concurrent_writers_conflict_on_the_same_ordered_key(tmp_path):
    manifest = _manifest(n=3, size=3, same_task=True)
    path = tmp_path / "ledger.jsonl"
    B.BatchLedger(path).reserve(manifest, "root-0")

    def try_reserve(index):
        try:
            return "ok", B.BatchLedger(path).reserve(manifest, "root-1", owner=f"owner-{index}")["root_id"]
        except B.BatchConflict:
            return "conflict", "root-1"

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(try_reserve, range(2)))
    assert sorted(status for status, _ in results) == ["conflict", "ok"]
    assert B.BatchLedger(path).snapshot()["halts"]


def test_concurrency_limit_refuses_without_halting_and_refills_after_terminal(tmp_path):
    manifest = _manifest(n=3, size=3, same_task=True)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    ledger.reserve(manifest, "root-0")
    ledger.reserve(manifest, "root-1")
    with pytest.raises(B.BatchStop, match="concurrency limit"):
        ledger.reserve(manifest, "root-2")
    assert not ledger.snapshot()["halts"]
    _record(manifest, ledger, "root-0")
    ledger.reserve(manifest, "root-2")


def test_receipt_requires_reservation_and_partial_ledger_line_halts(tmp_path):
    manifest = _manifest()
    path = tmp_path / "ledger.jsonl"
    ledger = B.BatchLedger(path)
    with pytest.raises(B.BatchStop, match="reservation"):
        ledger.record_receipt(manifest, _receipt(manifest, "root-0"))
    with path.open("ab") as handle:
        handle.write(b'{"schema":')
    with pytest.raises(B.BatchStop, match="invalid JSON"):
        ledger.snapshot()


@pytest.mark.parametrize("field,value,match", [
    ("pins", {}, "pins"),
    ("start_hash", "short", "start_hash"),
    ("run_ids", ["same", "same"], "repeats"),
    ("job_ids", ["same", "same"], "repeats"),
    ("order", [], "order"),
    ("charges", {"reserved": 1, "actual": None, "currency": "CNY"}, "non-negative"),
    ("missingness", [{"code": "mystery", "child": None, "detail": "x"}], "unknown missingness"),
])
def test_receipt_validator_refuses_bad_evidence(field, value, match):
    manifest = _manifest()
    receipt = _receipt(manifest, "root-0")
    receipt[field] = value
    with pytest.raises(B.BatchStop, match=match):
        B.validate_receipt(manifest, receipt)


def test_paired_receipt_requires_matching_aa():
    manifest = _manifest(paired=True)
    receipt = _receipt(manifest, "root-0")
    receipt["aa"]["pairs"][0]["restore_hash"] = "5" * 64
    with pytest.raises(B.BatchStop, match="A/A"):
        B.validate_receipt(manifest, receipt)


def test_scientific_failure_is_retained_and_never_retried(tmp_path):
    manifest = _manifest()
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="scientific_failure")
    assert B.retry_allowed(manifest, ledger, "root-0") is False


def test_partial_infrastructure_stop_preserves_completed_child_and_retries(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    ledger.reserve(manifest, "root-0")
    root = manifest.root("root-0")
    first, second = root["children"]
    receipt = _receipt(manifest, "root-0", status="infrastructure_stop")
    receipt["children"] = [copy.deepcopy(first)]
    receipt["run_ids"] = ["partial-run"]
    receipt["job_ids"] = ["partial-job"]
    receipt["seed_sets"] = [[first["seed"], *range(1000, 1000 + root["audit_policy"]["fresh_seeds"])]]
    receipt["order"] = [B.child_key(first)]
    receipt["checksums"] = {B.child_key(first): "4" * 64}
    receipt["resources"]["worker_runs"] = 1
    receipt["missingness"] = [{"code": "resolved", "child": B.child_key(second),
                               "detail": "child not started; reconciled"}]
    assert ledger.record_receipt(manifest, receipt) is True
    assert not ledger.snapshot()["halts"]
    assert B.retry_allowed(manifest, ledger, "root-0") is True
    _record(manifest, ledger, "root-0", attempt=2)
    ledger.close_batch(manifest, 1, reconciliation=_recon())


def test_single_infrastructure_retry_and_streak_cross_batch_boundary(tmp_path):
    manifest = _manifest(n=5, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    _record(manifest, ledger, "root-1", status="infrastructure_stop")
    assert B.retry_allowed(manifest, ledger, "root-1") is True
    _record(manifest, ledger, "root-1", attempt=2)
    ledger.close_batch(manifest, 1, reconciliation=_recon())
    _record(manifest, ledger, "root-2", status="infrastructure_stop")
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        B.retry_allowed(manifest, ledger, "root-2")
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-3")


def test_initial_reservation_refuses_out_of_order_gap(tmp_path):
    manifest = _manifest(n=3, size=3, same_task=True)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    with pytest.raises(B.BatchStop, match="out-of-order"):
        ledger.reserve(manifest, "root-1")
    assert ledger.snapshot()["halts"]
    ledger = B.BatchLedger(tmp_path / "ledger2.jsonl")
    with pytest.raises(B.BatchStop, match="out-of-order"):
        ledger.reserve(manifest, "root-2")
    assert ledger.snapshot()["halts"]


def test_empty_q2_root_and_short_final_batch_close(tmp_path):
    manifest = _manifest(n=3, size=2, stage_type="c_q2_digits_e2", empty=True, paper="C")
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    for root_id in ("root-0", "root-1"):
        _record(manifest, ledger, root_id, status="empty")
    close = ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert close["root_ids"] == ["root-0", "root-1"]
    _record(manifest, ledger, "root-2", status="empty")
    assert ledger.close_batch(manifest, 2, reconciliation=_recon())["root_ids"] == ["root-2"]


def test_batch_close_refuses_missing_and_halts(tmp_path):
    manifest = _manifest(n=2, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    with pytest.raises(B.BatchStop, match="terminal receipt"):
        ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-1")


def test_missing_run_receipt_durably_halts(tmp_path):
    manifest = _manifest(n=2, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    _record(manifest, ledger, "root-1", missingness=[
        {"code": "missing_run", "child": "full:20:keep:0:101", "detail": "synthetic missing run"},
    ])
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.close_batch(manifest, 1, reconciliation=_recon())


def test_retry_close_keeps_prior_attempt_and_final_receipt(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="infrastructure_stop")
    _record(manifest, ledger, "root-0", attempt=2)
    close = ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert len(close["receipt_sha256"]) == 2


def test_retry_maximum_and_second_failure_stop(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="infrastructure_stop")
    _record(manifest, ledger, "root-0", attempt=2, status="infrastructure_stop")
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        B.retry_allowed(manifest, ledger, "root-0")
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-0", attempt=3)


def test_unknown_billing_blocks_retry(tmp_path):
    manifest = _manifest(n=2, size=2, same_task=True)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    resolved = [{"code": "resolved", "child": B.child_key(child), "detail": "child not started; reconciled"}
                for child in manifest.root("root-0")["children"]]
    _record(manifest, ledger, "root-0", status="infrastructure_stop", charges_reconciled=False,
            missingness=resolved + [{"code": "unknown_billing", "child": None,
                                     "detail": "synthetic unknown charge"}])
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        B.retry_allowed(manifest, ledger, "root-0")
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-1")


def test_policy_stop_durably_halts_new_work(tmp_path):
    manifest = _manifest()
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="policy_stop")
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-1")


def test_close_receipt_hashes_follow_roster_order_not_root_id_lexical_order(tmp_path):
    data = _manifest_data(n=2, size=2, same_task=True)
    data["roots"][0]["root_id"] = "z-root"
    data["roots"][1]["root_id"] = "a-root"
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    first = _record(manifest, ledger, "z-root")
    second = _record(manifest, ledger, "a-root")
    close = ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert close["receipt_sha256"] == [B._sha(B._canonical(first)), B._sha(B._canonical(second))]
    assert ledger.snapshot()["closes"]


def test_close_replay_and_stored_hash_verification(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    first = ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert ledger.close_batch(manifest, 1, reconciliation=_recon()) == first
    lines = ledger.path.read_text().splitlines()
    close = json.loads(lines[-1])
    close["receipt_sha256"] = ["f" * 64]
    lines[-1] = json.dumps(close, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="inexact close"):
        ledger.close_batch(manifest, 1, reconciliation=_recon())
    with pytest.raises(B.BatchStop, match="inexact close"):
        ledger.snapshot()


def test_close_hash_chain_requires_order_and_detects_previous_hash_tamper(tmp_path):
    manifest = _manifest(n=3, size=1, same_task=True)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    with pytest.raises(B.BatchStop, match="preceding batch close"):
        ledger.reserve(manifest, "root-1")
    assert ledger.snapshot()["halts"]
    ledger = B.BatchLedger(tmp_path / "ledger2.jsonl")
    _record(manifest, ledger, "root-0")
    first = ledger.close_batch(manifest, 1, reconciliation=_recon())
    _record(manifest, ledger, "root-1")
    second = ledger.close_batch(manifest, 2, reconciliation=_recon())
    assert first["previous_close_sha256"] is None
    assert second["previous_close_sha256"] == B._close_digest(first)
    lines = ledger.path.read_text().splitlines()
    close = json.loads(lines[-1])
    close["previous_close_sha256"] = "f" * 64
    close["close_sha256"] = B._close_digest(close)
    lines[-1] = json.dumps(close, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="broken close hash chain"):
        ledger.snapshot()


def test_close_refuses_unresolved_reconciliation_and_halts(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    with pytest.raises(B.BatchStop, match="unresolved jobs"):
        ledger.close_batch(manifest, 1, reconciliation={**_recon(), "jobs": ["job-1"]})
    assert ledger.snapshot()["halts"]


def test_close_refuses_unknown_root(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    unknown = _receipt(manifest, "root-0")
    unknown["root_id"] = "unknown"
    unknown["run_ids"] = ["unknown-run"]
    unknown["job_ids"] = ["unknown-job"]
    with ledger._writer():
        ledger._append({"type": "receipt", "stage_digest": manifest.stage_digest,
                        "task": "task-0", "root_id": "unknown", "attempt": 1,
                        "receipt_sha256": B._sha(B._canonical(unknown)), "receipt": unknown})
    with pytest.raises(B.BatchStop, match="unknown root"):
        ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert ledger.snapshot()["halts"]


def test_manifest_is_deeply_immutable_and_batches_respect_task_boundaries():
    data = _manifest_data(n=3, size=4)
    for i, root in enumerate(data["roots"]):
        root["task"] = f"task-{i}"
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    assert [len(batch) for batch in manifest.batches()] == [1, 1, 1]
    manifest.data["roots"][0]["root_id"] = "mutated"
    manifest.roots[0]["root_id"] = "also-mutated"
    assert manifest.root("root-0")["root_id"] == "root-0"


def test_empty_q2_requires_reference_child_and_zero_branch_resources():
    manifest = _manifest(n=1, size=1, stage_type="c_q2_digits_e2", empty=True, paper="C")
    assert len(manifest.root("root-0")["children"]) == 3
    receipt = _receipt(manifest, "root-0", status="empty")
    assert receipt["children"][0]["arm"] == "reference"
    assert B.validate_receipt(manifest, receipt)["status"] == "empty"
    receipt["run_ids"] = ["unexpected"]
    with pytest.raises(B.BatchStop, match="must not carry run or job ids"):
        B.validate_receipt(manifest, receipt)
    receipt = _receipt(manifest, "root-0", status="empty")
    receipt["resources"]["worker_runs"] = 1
    with pytest.raises(B.BatchStop, match="zero branch resources"):
        B.validate_receipt(manifest, receipt)
    data = _manifest_data(n=1, size=1, stage_type="c_q2_digits_e2", empty=True, paper="C")
    data["roots"][0]["children"] = [child for child in data["roots"][0]["children"]
                                     if child["arm"] != "reference"]
    data["stage_digest"] = B.manifest_digest(data)
    modified = B.parse_manifest(data)
    with pytest.raises(B.BatchStop, match="reference child"):
        B.validate_receipt(modified, _receipt(modified, "root-0", status="empty"))
    with pytest.raises(B.BatchStop, match="Paper C Q2"):
        B.validate_receipt(_manifest(n=1, size=1, empty=True),
                           _receipt(_manifest(n=1, size=1, empty=True), "root-0", status="empty"))


def test_validator_rejects_alias_children_seed_drift_and_checksum_names():
    manifest = _manifest()
    receipt = _receipt(manifest, "root-0")
    receipt["children"][0]["cap"] = 20.0
    with pytest.raises(B.BatchStop, match="children"):
        B.validate_receipt(manifest, receipt)
    receipt = _receipt(manifest, "root-0")
    receipt["seed_sets"][0].append(9999)
    with pytest.raises(B.BatchStop, match="seed set"):
        B.validate_receipt(manifest, receipt)
    receipt = _receipt(manifest, "root-0")
    receipt["checksums"] = {"wrong": "4" * 64}
    with pytest.raises(B.BatchStop, match="checksums"):
        B.validate_receipt(manifest, receipt)
    receipt = _receipt(manifest, "root-0")
    receipt["run_ids"] = receipt["run_ids"][:1]
    with pytest.raises(B.BatchStop, match="align"):
        B.validate_receipt(manifest, receipt)


def test_reserve_enforces_accounting_caps(tmp_path):
    data = _manifest_data(n=1, size=1)
    data["accounting"]["caps"]["worker_runs"] = 1
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    with pytest.raises(B.BatchStop, match="accounting cap"):
        ledger.reserve(manifest, "root-0")
    assert ledger.snapshot()["halts"]


def test_identical_retry_reservation_and_receipt_replay_after_reentry(tmp_path):
    manifest = _manifest(n=1, size=1)
    path = tmp_path / "ledger.jsonl"
    first = B.BatchLedger(path)
    _record(manifest, first, "root-0", status="infrastructure_stop")
    second = B.BatchLedger(path)
    second.reserve(manifest, "root-0", attempt=2)
    receipt = _receipt(manifest, "root-0", attempt=2)
    assert second.record_receipt(manifest, receipt) is True
    before = path.read_bytes()
    reentered = B.BatchLedger(path)
    assert reentered.reserve(manifest, "root-0", attempt=2)["attempt"] == 2
    assert reentered.record_receipt(manifest, receipt) is False
    assert path.read_bytes() == before


def test_receipt_envelope_hash_tamper_halts_on_read(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    lines = ledger.path.read_text().splitlines()
    envelope = json.loads(lines[-1])
    envelope["receipt_sha256"] = "f" * 64
    lines[-1] = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="receipt hash"):
        ledger.snapshot()


def test_receipt_envelope_identity_must_match_payload(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    lines = ledger.path.read_text().splitlines()
    envelope = json.loads(lines[-1])
    envelope["root_id"] = "other-root"
    lines[-1] = json.dumps(envelope, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="envelope differs"):
        ledger.snapshot()


def test_close_accounting_includes_retry_attempts(tmp_path):
    data = _manifest_data(n=1, size=1)
    data["roots"][0]["budgets"]["worker_runs"] = 2
    data["roots"][0]["budgets"]["manager_calls"] = 2
    data["accounting"]["caps"]["worker_runs"] = 10
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="infrastructure_stop", resources={
        "worker_runs": 2, "manager_calls": 1, "device_seconds": 1.0, "cpu_seconds": 1.0, "tokens": 0,
    })
    _record(manifest, ledger, "root-0", attempt=2)
    assert B._accounting_totals(manifest, ledger.snapshot())["worker_runs"] == 4
    ledger.close_batch(manifest, 1, reconciliation=_recon())


def test_lost_ack_is_retryable_only_after_resolution(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="infrastructure_stop", failure_cause="infrastructure_lost_ack")
    assert B.retry_allowed(manifest, ledger, "root-0") is True


def test_stage_cumulative_accounting_includes_outstanding_and_proposed(tmp_path):
    data = _manifest_data(n=3, size=3, same_task=True)
    for root in data["roots"]:
        root["budgets"]["worker_runs"] = 2
    data["accounting"]["caps"]["worker_runs"] = 5
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    ledger.reserve(manifest, "root-1")
    assert B._accounting_totals(manifest, ledger.snapshot())["worker_runs"] == 4
    with pytest.raises(B.BatchStop, match="accounting cap"):
        ledger.reserve(manifest, "root-2")
    assert ledger.snapshot()["halts"]


def test_distinct_root_streak_must_be_two():
    data = _manifest_data(n=3, size=3, same_task=True)
    data["retry"]["distinct_root_streak"] = 3
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="must be 2"):
        B.parse_manifest(data)


@pytest.mark.parametrize("permission,allowlist", [("none", ["infrastructure_node"]), ("one_infrastructure_retry", [])])
def test_non_retryable_infrastructure_failure_halts(tmp_path, permission, allowlist):
    data = _manifest_data(n=2, size=1)
    data["retry"]["permission"] = permission
    data["retry"]["allowlist"] = allowlist
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0", status="infrastructure_stop")
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-1")


def test_accounting_formula_unit_and_integer_precision():
    data = _manifest_data(n=1, size=1)
    data["accounting"]["formulas"]["worker_runs"] = "sum(manager_calls)"
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="formula unit"):
        B.parse_manifest(data)
    data = _manifest_data(n=1, size=1)
    data["roots"][0]["budgets"]["worker_runs"] = 1
    data["accounting"]["caps"]["worker_runs"] = 2 ** 53
    data["stage_digest"] = B.manifest_digest(data)
    manifest = B.parse_manifest(data)
    snapshot = {"receipts": {("s", "t", "r", 1): {"stage_digest": manifest.stage_digest, "receipt": {
        "resources": {"worker_runs": 2 ** 53, "manager_calls": 0},
        "charges": {"reserved": 0, "actual": 0}}}},
        "intents": {("s", "t", "r", 2): {"stage_digest": manifest.stage_digest,
                                         "reservation": {"worker_runs": 1, "manager_calls": 0,
                                                         "reserved_charge": 0}}}}
    assert B._accounting_totals(manifest, snapshot)["worker_runs"] == 2 ** 53 + 1
    with pytest.raises(B.BatchStop, match="accounting cap"):
        B._check_accounting(manifest, snapshot)


def test_receipt_resource_budgets_and_invalid_receipt_halt(tmp_path):
    manifest = _manifest(n=1, size=1)
    receipt = _receipt(manifest, "root-0")
    receipt["resources"]["device_seconds"] = manifest.root("root-0")["budgets"]["device_seconds"] + 1
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    with pytest.raises(B.BatchStop, match="root budgets"):
        ledger.record_receipt(manifest, receipt)
    assert ledger.snapshot()["halts"]


def test_actual_process_crash_leaves_refusable_partial_ledger(tmp_path):
    path = tmp_path / "ledger.jsonl"
    code = "import os,sys; from pathlib import Path; Path(sys.argv[1]).write_bytes(b'{\"schema\":'); os._exit(7)"
    result = subprocess.run([sys.executable, "-c", code, str(path)])
    assert result.returncode == 7
    with pytest.raises(B.BatchStop, match="invalid JSON"):
        B.BatchLedger(path).snapshot()


def test_run_ids_are_unique_across_roots_and_attempts(tmp_path):
    manifest = _manifest(n=2, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    first = _record(manifest, ledger, "root-0")
    ledger.reserve(manifest, "root-1")
    with pytest.raises(B.BatchStop, match="repeats run ids"):
        ledger.record_receipt(manifest, _receipt(manifest, "root-1", run_ids=first["run_ids"]))
    assert ledger.snapshot()["halts"]


def test_job_ids_are_unique_across_roots_and_owner_must_match(tmp_path):
    manifest = _manifest(n=2, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    first = _record(manifest, ledger, "root-0")
    ledger.reserve(manifest, "root-1", owner="other")
    with pytest.raises(B.BatchStop, match="owner differs"):
        ledger.record_receipt(manifest, _receipt(manifest, "root-1", owner="local"))
    assert ledger.snapshot()["halts"]
    ledger = B.BatchLedger(tmp_path / "ledger2.jsonl")
    first = _record(manifest, ledger, "root-0")
    ledger.reserve(manifest, "root-1")
    with pytest.raises(B.BatchStop, match="repeats job ids"):
        ledger.record_receipt(manifest, _receipt(manifest, "root-1", job_ids=first["job_ids"]))
    assert ledger.snapshot()["halts"]


def test_missingness_child_and_duplicate_rows_are_refused(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    receipt = _receipt(manifest, "root-0", missingness=[
        {"code": "missing_run", "child": "not-a-child", "detail": "x"},
    ])
    with pytest.raises(B.BatchStop, match="missingness child"):
        ledger.record_receipt(manifest, receipt)
    assert ledger.snapshot()["halts"]
    receipt = _receipt(manifest, "root-0", missingness=[
        {"code": "resolved", "child": None, "detail": "x"},
        {"code": "resolved", "child": None, "detail": "x"},
    ])
    with pytest.raises(B.BatchStop, match="repeats a missingness"):
        B.validate_receipt(manifest, receipt)


def test_nonfinite_and_unhashable_receipts_halt(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    receipt = _receipt(manifest, "root-0")
    receipt["resources"]["device_seconds"] = float("nan")
    with pytest.raises(B.BatchStop, match="finite"):
        ledger.record_receipt(manifest, receipt)
    assert ledger.snapshot()["halts"]
    ledger = B.BatchLedger(tmp_path / "ledger2.jsonl")
    receipt = _receipt(manifest, "root-0")
    receipt["status"] = []
    with pytest.raises(B.BatchStop, match="status"):
        ledger.record_receipt(manifest, receipt)
    assert ledger.snapshot()["halts"]


def test_unresolved_lost_ack_halts_instead_of_retrying(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    resolved = [{"code": "resolved", "child": B.child_key(child), "detail": "child not started; reconciled"}
                for child in manifest.root("root-0")["children"]]
    _record(manifest, ledger, "root-0", status="infrastructure_stop", failure_cause="infrastructure_lost_ack",
            missingness=resolved + [{"code": "unresolved_job", "child": None, "detail": "ack unknown"}])
    assert ledger.snapshot()["halts"]
    with pytest.raises(B.BatchStop, match="halted"):
        B.retry_allowed(manifest, ledger, "root-0")


def test_process_crash_after_reservation_is_reconciled_on_reentry(tmp_path):
    data = _manifest_data(n=1, size=1)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(data))
    ledger_path = tmp_path / "ledger.jsonl"
    code = ("import json,os,sys; from pathlib import Path; from r1.batch import policy as B; "
            "m=B.parse_manifest(json.loads(Path(sys.argv[1]).read_text())); "
            "B.BatchLedger(sys.argv[2]).reserve(m,'root-0'); os._exit(9)")
    result = subprocess.run([sys.executable, "-c", code, str(manifest_path), str(ledger_path)])
    assert result.returncode == 9
    manifest = B.parse_manifest(data)
    ledger = B.BatchLedger(ledger_path)
    assert ledger.snapshot()["intents"]
    with pytest.raises(B.BatchStop, match="unresolved intent"):
        ledger.close_batch(manifest, 1, reconciliation=_recon())
    assert ledger.snapshot()["halts"]


def test_reentry_from_a_different_checkout_reuses_the_durable_intent(tmp_path):
    data = _manifest_data(n=1, size=1)
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(json.dumps(data))
    ledger_path = tmp_path / "ledger.jsonl"
    checkout_a, checkout_b = tmp_path / "checkout-a", tmp_path / "checkout-b"
    repo = Path(__file__).parents[2]
    for checkout in (checkout_a, checkout_b):
        (checkout / "r1" / "batch").mkdir(parents=True)
        shutil.copy2(repo / "r1" / "__init__.py", checkout / "r1" / "__init__.py")
        (checkout / "r1" / "batch" / "__init__.py").write_text("")
        shutil.copy2(repo / "r1" / "batch" / "policy.py", checkout / "r1" / "batch" / "policy.py")
    env_a = dict(os.environ, PYTHONPATH=str(checkout_a))
    env_b = dict(os.environ, PYTHONPATH=str(checkout_b))
    crash = ("import json,os,sys; from pathlib import Path; from r1.batch import policy as B; "
             "m=B.parse_manifest(json.loads(Path(sys.argv[1]).read_text())); "
             "B.BatchLedger(sys.argv[2]).reserve(m,'root-0'); os._exit(9)")
    result = subprocess.run([sys.executable, "-c", crash, str(manifest_path), str(ledger_path)],
                            cwd=checkout_a, env=env_a)
    assert result.returncode == 9
    reentry = ("import json,sys; from pathlib import Path; from r1.batch import policy as B; "
               "m=B.parse_manifest(json.loads(Path(sys.argv[1]).read_text())); "
               "print(B.BatchLedger(sys.argv[2]).reserve(m,'root-0')['attempt'])")
    result = subprocess.run([sys.executable, "-c", reentry, str(manifest_path), str(ledger_path)],
                            cwd=checkout_b, env=env_b, check=True, capture_output=True, text=True)
    assert result.stdout.strip() == "1"
    assert len(B.BatchLedger(ledger_path).snapshot()["intents"]) == 1


def test_close_hash_deletion_and_reorder_are_detected_on_read(tmp_path):
    manifest = _manifest(n=2, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    _record(manifest, ledger, "root-1")
    ledger.close_batch(manifest, 1, reconciliation=_recon())
    original = ledger.path.read_text().splitlines()
    for hashes in ([], list(reversed(json.loads(original[-1])["receipt_sha256"]))):
        lines = list(original)
        close = json.loads(lines[-1])
        close["receipt_sha256"] = hashes
        lines[-1] = json.dumps(close, sort_keys=True, separators=(",", ":"))
        ledger.path.write_text("\n".join(lines) + "\n")
        with pytest.raises(B.BatchStop, match="close structure" if not hashes else "inexact close"):
            ledger.snapshot()


def test_close_hash_cross_stage_substitution_is_detected(tmp_path):
    first = _manifest(n=1, size=1)
    second_data = _manifest_data(n=1, size=1)
    second_data["stage_id"] = "other-stage"
    second_data["stage_digest"] = B.manifest_digest(second_data)
    second = B.parse_manifest(second_data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(first, ledger, "root-0")
    _record(second, ledger, "root-0")
    ledger.close_batch(first, 1, reconciliation=_recon())
    lines = ledger.path.read_text().splitlines()
    close = json.loads(lines[-1])
    close["receipt_sha256"] = [json.loads(lines[-2])["receipt_sha256"]]
    lines[-1] = json.dumps(close, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="inexact close"):
        ledger.snapshot()


@pytest.mark.parametrize("mutation", ["root_id", "missing_reconciliation", "nonempty_reconciliation"])
def test_close_metadata_tampering_is_detected_on_read(tmp_path, mutation):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    ledger.close_batch(manifest, 1, reconciliation=_recon())
    lines = ledger.path.read_text().splitlines()
    close = json.loads(lines[-1])
    if mutation == "root_id":
        close["root_id"] = "other"
    elif mutation == "missing_reconciliation":
        del close["reconciliation"]
    else:
        close["reconciliation"]["jobs"] = ["job-1"]
    lines[-1] = json.dumps(close, sort_keys=True, separators=(",", ":"))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="close metadata"):
        ledger.snapshot()


def test_duplicate_run_id_in_legacy_receipt_is_detected_on_read(tmp_path):
    manifest = _manifest(n=2, size=2)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    first = _record(manifest, ledger, "root-0")
    ledger.reserve(manifest, "root-1")
    second = _receipt(manifest, "root-1", run_ids=first["run_ids"])
    lines = ledger.path.read_text().splitlines()
    fence = max(json.loads(line)["writer_fence"] for line in lines) + 1
    envelope = {"schema": B.LEDGER_SCHEMA, "writer_fence": fence, "type": "receipt",
                "stage_digest": manifest.stage_digest, "task": "task-0", "root_id": "root-1",
                "attempt": 1, "receipt_sha256": B._sha(B._canonical(second)), "receipt": second}
    lines.append(json.dumps(envelope, sort_keys=True, separators=(",", ":")))
    ledger.path.write_text("\n".join(lines) + "\n")
    with pytest.raises(B.BatchStop, match="duplicates a run id"):
        ledger.snapshot()


@pytest.mark.parametrize("mutation", ["nan_cap", "paper_list", "retry_list", "terminal_list"])
def test_malformed_manifest_is_normalized_to_batch_stop(mutation):
    data = _manifest_data()
    if mutation == "nan_cap":
        data["accounting"]["caps"]["worker_runs"] = float("nan")
    elif mutation == "paper_list":
        data["scope"]["paper"] = []
    elif mutation == "retry_list":
        data["retry"]["permission"] = []
    else:
        data["terminal_statuses"] = [[], "complete", "scientific_failure", "empty", "infrastructure_stop"]
    if mutation != "nan_cap":
        data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop):
        B.parse_manifest(data)


def test_stable_stage_owner_survives_reentry(tmp_path):
    manifest = _manifest(n=1, size=1)
    path = tmp_path / "ledger.jsonl"
    first = B.BatchLedger(path).reserve(manifest, "root-0")
    second = B.BatchLedger(path).reserve(manifest, "root-0")
    assert first["owner"] == second["owner"] == B.stage_owner(manifest)


def test_halt_is_scoped_to_one_stage(tmp_path):
    first = _manifest(n=1, size=1)
    second_data = _manifest_data(n=1, size=1)
    second_data["stage_id"] = "other-stage"
    second_data["stage_digest"] = B.manifest_digest(second_data)
    second = B.parse_manifest(second_data)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(first, ledger, "root-0", status="policy_stop")
    assert ledger.snapshot()["halts"][0]["stage_digest"] == first.stage_digest
    assert ledger.reserve(second, "root-0")["stage_digest"] == second.stage_digest


def test_retry_gap_holds_without_halting_then_allows(tmp_path):
    manifest = _manifest(n=3, size=3, same_task=True)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    ledger.reserve(manifest, "root-0")
    ledger.reserve(manifest, "root-1")
    _record(manifest, ledger, "root-1", status="infrastructure_stop")
    assert not ledger.snapshot()["halts"]
    with pytest.raises(B.RetryHeld):
        ledger.reserve(manifest, "root-1", attempt=2)
    assert not ledger.snapshot()["halts"]
    _record(manifest, ledger, "root-0")
    assert ledger.reserve(manifest, "root-1", attempt=2)["attempt"] == 2


def test_empty_q2_reference_run_cost_is_validated_and_accounted():
    manifest = _manifest(n=1, size=1, stage_type="c_q2_digits_e2", empty=True, paper="C")
    receipt = _receipt(manifest, "root-0", status="empty")
    receipt["reference_run"] = {
        "run_id": "reference-run",
        "job_id": "reference-job",
        "resources": {"worker_runs": 1, "manager_calls": 0, "device_seconds": 1.0,
                      "cpu_seconds": 0.1, "tokens": 0},
        "actual_charge": 1.0,
    }
    assert B.validate_receipt(manifest, receipt)["status"] == "empty"
    assert B.receipt_run_ids(receipt) == ["reference-run"]
    assert B.receipt_job_ids(receipt) == ["reference-job"]
    assert B.receipt_resource_totals(receipt)["worker_runs"] == 1
    assert B.receipt_actual_charge(receipt) == 1.0
    receipt["reference_run"]["actual_charge"] = 11.0
    with pytest.raises(B.BatchStop, match="exceeds its reservation"):
        B.validate_receipt(manifest, receipt)


def test_unicode_confusable_identifier_is_refused():
    data = _manifest_data(n=1, size=1)
    data["stage_id"] = "g\u0430te-read"
    data["stage_digest"] = B.manifest_digest(data)
    with pytest.raises(B.BatchStop, match="ASCII"):
        B.parse_manifest(data)


def test_compute_status_mapping_includes_empty_and_stops():
    from types import SimpleNamespace
    assert B.map_compute_status(SimpleNamespace(state="done", exit=0, infrastructure_reason=None)) == "complete"
    assert B.map_compute_status(SimpleNamespace(state="done", exit=0, infrastructure_reason=None), {"status": "empty"}) == "empty"
    assert B.map_compute_status(SimpleNamespace(state="failed", exit=1, infrastructure_reason="infrastructure_node")) == "infrastructure_stop"
    assert B.map_compute_status(SimpleNamespace(state="failed", exit=1, infrastructure_reason=None)) == "scientific_failure"


def test_invalid_receipt_halt_uses_manifest_stage_not_untrusted_digest(tmp_path):
    manifest = _manifest(n=1, size=1)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    receipt = _receipt(manifest, "root-0")
    receipt["stage_digest"] = "f" * 64
    with pytest.raises(B.BatchStop, match="stage_digest"):
        ledger.record_receipt(manifest, receipt)
    assert ledger.snapshot()["halts"][0]["stage_digest"] == manifest.stage_digest
    with pytest.raises(B.BatchStop, match="halted"):
        ledger.reserve(manifest, "root-0")


def test_local_close_builder_requires_predecessor(tmp_path):
    manifest = _manifest(n=2, size=1, same_task=True)
    ledger = B.BatchLedger(tmp_path / "ledger.jsonl")
    _record(manifest, ledger, "root-0")
    first = ledger.close_batch(manifest, 1, reconciliation=_recon())
    _record(manifest, ledger, "root-1")
    snapshot = ledger.snapshot()
    second = B.build_batch_close(manifest, snapshot, 2, reconciliation=_recon())
    assert second["previous_close_sha256"] == first["close_sha256"]
    prior = snapshot["closes"][(manifest.stage_digest, "__batch__", "1", 0)]
    prior["root_ids"] = ["tampered"]
    with pytest.raises(B.BatchStop, match="invalid close hash"):
        B.build_batch_close(manifest, snapshot, 2, reconciliation=_recon())
