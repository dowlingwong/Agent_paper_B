"""Independent review checks for §4A v5 code (local/20261217-32, tier 2).

These tests encode the two review questions in the card.  Each fails on the
reviewed branch 5efb54ba6998dc420552e0ed0076bb0aa68ffec0 and demonstrates a
legitimate pair stopped by the new pair check or a call/CPU path not guarded.
"""
from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time

import pytest

from r1.c3 import a4_campaign_runner as R
from r1.c3.d3 import audit as G6
from r1.c3.d3.snapshots import config_sha256
from r1.tests import test_a4_pilot_batch as PB


def _drop_a4_rows(cdir, *, trial: int, epoch: str) -> None:
    path = cdir / "a4_ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    path.write_text("".join(
        json.dumps(row, sort_keys=True) + "\n" for row in rows
        if not (row["record"]["randomization"]["request_index"] == trial
                and row["record"]["randomization"]["epoch"] == epoch)))


def _set_ledger(cdir, trial: int, **changes) -> None:
    path = cdir / "ledger.jsonl"
    rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
    for row in rows:
        if row["budget_index"] == trial:
            row.update(changes)
    path.write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))


def test_review_v5_clean_pair_request_without_proposal_is_stopped(tmp_path):
    """A request without a proposal has E0/E2 a4 rows but no E1 row in the harness."""
    fx = PB._pair_fixture(tmp_path / "no-proposal")
    for folder in fx["cdirs"].values():
        _set_ledger(folder, 2, decision="failed_invalid", execution_status="failed",
                    validity_status="valid", failure_category="proposal_precondition_failed",
                    parsed_metrics={})
        _drop_a4_rows(folder, trial=2, epoch="E1")
    public, private = PB._check_pair(fx)
    # Both arms follow the same legitimate precondition-failure path; no
    # pre-divergence difference exists.
    assert public["status"] == "pass", (public, private)


def test_review_v5_manager_search_call_bypasses_budget_guard():
    """The harness calls propose_next_trial; _BudgetedManager only wraps propose."""
    class Manager:
        deterministic = True

        def __init__(self):
            self.calls = 0

        def propose_next_trial(self, *args, **kwargs):
            self.calls += 1
            return "proposal"

    guard = R.BudgetGuard({"charged_runs_first": 5, "manager_requests_first": 1,
                           "pair_hours_first": 1.0}, 1)
    inner = Manager()
    wrapped = R._BudgetedManager(inner, guard)
    assert wrapped.propose_next_trial(None, None, None) == "proposal"
    assert inner.calls == 1 and guard.requests == 1
    with pytest.raises(R.BudgetStop):
        wrapped.propose_next_trial(None, None, None)


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def test_review_v5_audit_detached_descendant_is_not_charged_or_ended(tmp_path):
    """A fit child that starts a new session leaves a descendant outside the GPU/CPU group."""
    marker = tmp_path / "detached.pid"
    spawned = {"count": 0}

    def runner(node, files, seeds):
        if spawned["count"] == 0:
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", "import time; time.sleep(30)"],
                start_new_session=True)
            marker.write_text(str(proc.pid))
            spawned["count"] += 1
        digest = config_sha256(files)
        return [G6.Run(seed=int(s), metric=1.0 + 0.001 * int(s),
                       run_sha256=hashlib.sha256(f"{digest}:{s}".encode()).hexdigest())
                for s in seeds]

    try:
        records = PB._run_audit(PB._synthetic_plan(tmp_path), tmp_path / "out",
                                sigma_by_task={"digits_mlp": 0.5}, runner=runner,
                                audit_cpu_hours_limit=4.3)
        assert records["status"] == "COMPLETE"
        pid = int(marker.read_text())
        assert not _alive(pid), "detached audit descendant survived after the audit fit"
    finally:
        if marker.exists():
            pid = int(marker.read_text())
            if _alive(pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass

def test_review_v5_search_call_detached_descendant_survives_timeout(tmp_path):
    """A timed-out search child can leave a new-session descendant outside its process group."""
    marker = tmp_path / "search-detached.pid"

    class EscapingWorker:
        mode = "escaping"

        def run_trial(self, *args, **kwargs):
            proc = subprocess.Popen(
                [sys.executable, "-B", "-c", "import time; time.sleep(30)"],
                start_new_session=True)
            marker.write_text(str(proc.pid))
            time.sleep(5)

        def run_trial_at_seed(self, *args, **kwargs):
            return self.run_trial(*args, **kwargs)

    try:
        wrapped = R._SearchLimitWorker(EscapingWorker(), limit_s=0.3)
        with pytest.raises(R.WorkerLimitHit):
            wrapped.run_trial(None, None, 0)
        pid = int(marker.read_text())
        assert not _alive(pid), "detached search descendant survived the search timeout"
    finally:
        if marker.exists():
            pid = int(marker.read_text())
            if _alive(pid):
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
