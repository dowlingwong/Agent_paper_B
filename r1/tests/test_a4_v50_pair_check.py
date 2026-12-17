"""§4A confirmation pair check: rows behind the last ledger trial and acknowledged stops.

Synthetic fixtures and test seeds only (local/20261217-50, part B).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from r1.c3 import a4_pair_check as PC
from r1.tests import test_a4_pilot_batch as PT


def _a4_row(seq: int, trial: int, epoch: str, action: str, history: str,
            proposal: str | None = None) -> dict:
    proposal = proposal if proposal is not None else f"p-{trial}-{epoch}"
    return {
        "seq": seq, "prev": "0" * 64, "hash": "0" * 64,
        "record": {
            "prefix_sha256": hashlib.sha256(history.encode()).hexdigest(),
            "proposal_sha256": hashlib.sha256(proposal.encode()).hexdigest(),
            "charges": {"worker_runs_used": trial - 1},
            "randomization": {"action_selected": action, "epoch": epoch,
                              "request_index": trial},
        },
    }


def _append_rows(cdir: Path, trial: int, rows_spec) -> None:
    path = cdir / "a4_ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for epoch, action, history in rows_spec:
        rows.append(_a4_row(len(rows), trial, epoch, action, history))
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


def _set_stop(fx: dict, arm: str, *, ended_on: str = "stop") -> None:
    fx["terminals"][arm].update({"status": "STOP", "stop_class": "limit_hit",
                                 "error": "WorkerLimitHit"})
    path = fx["cdirs"][arm] / "snapshots" / "final.json"
    doc = json.loads(path.read_text())
    doc["final"] = True
    doc["ended_on"] = ended_on
    path.write_text(json.dumps(doc, sort_keys=True) + "\n")


def _stopped_fixture(tmp_path: Path, name: str) -> dict:
    fx = PT._pair_fixture(tmp_path / name, n_trials=4, arms=("F", "X"))
    for arm in ("F", "X"):
        _set_stop(fx, arm)
    return fx


def _extend_ledger_and_rows(fx: dict, arm: str, trial: int) -> None:
    """Add a ledger row and matching E0/E1/E2 rows to a COMPLETE arm."""
    cdir = fx["cdirs"][arm]
    ledger_path = cdir / "ledger.jsonl"
    rows = [json.loads(line) for line in ledger_path.read_text().splitlines() if line.strip()]
    rows.append(dict(rows[0], budget_index=trial))
    ledger_path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    _append_rows(cdir, trial, [
        ("E0", "continue", f"h-{trial}-E0"),
        ("E1", "continue", f"h-{trial}-E1"),
        ("E2", "continue", f"h-{trial}-E2"),
    ])
    fx["terminals"][arm]["spending"]["worker_runs"] = len(rows)


def test_partial_rows_differ_behind_last_trial_are_refused(tmp_path):
    fx = _stopped_fixture(tmp_path, "partial-differ")
    _append_rows(fx["cdirs"]["F"], 5, [("E0", "continue", "h-5-E0"),
                                       ("E1", "continue", "hist-F")])
    _append_rows(fx["cdirs"]["X"], 5, [("E0", "continue", "h-5-E0"),
                                       ("E1", "continue", "hist-X")])
    public, private = PT._check_pair(fx)
    assert public["status"] == "history_mismatch"
    assert private["field"] == "history"


def test_partial_rows_equal_behind_last_trial_pass(tmp_path):
    fx = _stopped_fixture(tmp_path, "partial-equal")
    for arm in ("F", "X"):
        _append_rows(fx["cdirs"][arm], 5, [("E0", "continue", "h-5-E0"),
                                           ("E1", "continue", "h-5-E1")])
    public, _private = PT._check_pair(fx)
    assert public["status"] == "pass"


def test_one_sided_partial_row_behind_last_trial_is_refused(tmp_path):
    fx = _stopped_fixture(tmp_path, "partial-one-sided")
    _append_rows(fx["cdirs"]["F"], 5, [("E0", "continue", "h-5-E0"),
                                       ("E1", "continue", "h-5-E1")])
    _append_rows(fx["cdirs"]["X"], 5, [("E0", "continue", "h-5-E0")])
    public, private = PT._check_pair(fx)
    assert public["status"] == "row_alignment_mismatch"
    assert private["kind"] == "missing_action_row"


def test_acknowledged_stop_at_next_trial_passes_as_an_action_divergence(tmp_path):
    fx = PT._pair_fixture(tmp_path / "stop-vs-continue", n_trials=4, arms=("F", "X"))
    _set_stop(fx, "F")
    _append_rows(fx["cdirs"]["F"], 5, [("E0", "stop", "h-5-E0")])
    _extend_ledger_and_rows(fx, "X", 5)
    public, private = PT._check_pair(fx)
    assert public["status"] == "pass"
    assert private["kind"] == "execute_action"


def test_both_acknowledged_stops_with_equal_rows_pass(tmp_path):
    fx = _stopped_fixture(tmp_path, "both-stop")
    for arm in ("F", "X"):
        _append_rows(fx["cdirs"][arm], 5, [("E0", "stop", "h-5-E0")])
    public, _private = PT._check_pair(fx)
    assert public["status"] == "pass"
