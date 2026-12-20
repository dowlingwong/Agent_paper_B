"""§4F clock map (compute/20261219-75 add. 133/134; owner B4F-SEGMENT-20 item 3; Science checkpoint criteria
item 8). Tier-2 CPU; no GPU, no launch, no contact, no spending. Everything changed here is INACTIVE.

* T1: on the exclusive path the held-card charge of a settled unit runs through the confirmed release
  (the caller's sample is taken before the release); the default path is unchanged;
* integration point: ``B4FUnitRunner.clock_state`` is read-only;
* W1: the 600 s worker cutoff is the outer ``_SearchLimitWorker`` clock; it fires before the inner
  LocalWorker subprocess timeout of the same length, so a slow run ends as ``WorkerLimitHit`` (arm STOP
  ``limit_hit``), never as a failed trial. Shown, not changed.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_controller as BC
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_ladder as L
from r1.c3 import b4f_roster as RO
from r1.c3 import b4f_runner as BR


class _Clock:
    def __init__(self, t: float):
        self.t = t

    def __call__(self) -> float:
        return self.t


def _runner(tmp_path: Path, clock: _Clock, *, exclusive: bool):
    roster = RO.build_roster(n=14)
    cid = sorted(roster["starts"], key=lambda r: r["order"])[0]["campaign_id"]
    kw = {}
    if exclusive:
        ctl = BC.Controller(tmp_path / "ctl", roster)
        kw = {"controller_link": ctl.unit_link(cid, ladder=L.make_ladder(time.time(), 30579.0, 30604.0)),
              "exclusive_path": True}
    return BR.B4FUnitRunner(unit_id=cid, attempt_id=cid + "__a01", host="h", card="GPU-x",
                            attempt_root=tmp_path / "a", budget_state_path=tmp_path / "b.json",
                            storage_state_path=tmp_path / "s.json",
                            release_primary=lambda u, r: {"released": True},
                            release_fallback=lambda u, r: {"released": True}, clock=clock, **kw)


def _admit(r, tmp_path: Path) -> None:
    # the same call site 0 as B4FUnitRunner.admit: a fresh ledger reconciliation, then the budget admission
    (tmp_path / "launch").mkdir(exist_ok=True)
    assert r.budget.reconcile_attempt_directories([str(tmp_path / "launch")],
                                                  exclude_paths=(r.attempt_root,))["reconciled"]
    r.budget.admit(r.unit_id, [r.card], 100.0, ladder=r.ladder_ceiling(100.0))


@pytest.mark.parametrize("exclusive", [True, False])
def test_t1_release_is_charged_on_the_exclusive_path_only(tmp_path, monkeypatch, exclusive):
    clock = _Clock(100.0)
    r = _runner(tmp_path, clock, exclusive=exclusive)
    try:
        _admit(r, tmp_path)
        r.admitted = True
        clock.t = 102.0                                     # the caller's pre-release sample: 2.0 card-s

        def slow_release(reason, **_):
            clock.t = 104.5                                 # release confirmed 2.5 s later (< 5 s detection)
            r._release_confirmed = True
            return {"released": True}
        monkeypatch.setattr(r, "_bounded_release_unit", slow_release)
        rec = r.settle(status="complete", actual_card_seconds=2.0)
    finally:
        if r.budget.deadman is not None:
            r.budget.deadman.stop()
    assert rec["status"] == "complete" and not rec["uncertain"]
    if exclusive:
        assert rec["charged_card_seconds"] == pytest.approx(4.5)
        assert rec["evidence"]["charged_through_release"]["sampled_card_seconds"] == 2.0
    else:
        assert rec["charged_card_seconds"] == pytest.approx(2.0)     # default path unchanged (finding T1)
        assert "charged_through_release" not in rec["evidence"]


def test_clock_state_is_read_only_and_keeps_the_admission_instant(tmp_path):
    clock = _Clock(100.0)
    r = _runner(tmp_path, clock, exclusive=True)
    try:
        _admit(r, tmp_path)
        clock.t = 103.0
        before = json.dumps(r.budget.state, sort_keys=True, default=str)
        audit_before = json.dumps(r.audit_guard.state, sort_keys=True, default=str)
        s = r.clock_state()
        assert json.dumps(r.budget.state, sort_keys=True, default=str) == before
        assert json.dumps(r.audit_guard.state, sort_keys=True, default=str) == audit_before
        assert s["held_card"]["started_at"] == 100.0 and s["held_card"]["wall_held_card_seconds"] == 3.0
        assert s["held_card"]["ladder"] is not None
        assert 30000.0 < s["held_card"]["deadline_card_seconds"] <= 30519.0
        assert s["pending"]["active_unit_id"] == r.unit_id and s["stop"]["budget_stopped"] is False
        s["held_card"]["started_at"] = 0.0                  # the copy cannot reach the guard
        assert r.budget.state["active"]["started_at"] == 100.0
    finally:
        if r.budget.deadman is not None:
            r.budget.deadman.stop()


class _SlowSetupInner:
    """Setup before the command, then a command with its own timeout equal to the outer limit."""

    def __init__(self, setup_s: float, command_s: float, inner_timeout_s: float):
        self.setup_s, self.command_s, self.inner_timeout_s = setup_s, command_s, inner_timeout_s

    def run_trial(self):
        time.sleep(self.setup_s)
        t0 = time.monotonic()
        while time.monotonic() - t0 < self.command_s:
            if time.monotonic() - t0 >= self.inner_timeout_s:
                return "failed_trial_inner_timeout"        # what LocalWorker returns on TimeoutExpired
            time.sleep(0.01)
        return "ok"


def test_w1_outer_600s_clock_fires_before_the_inner_worker_timeout():
    limit = 0.6
    w = R4._SearchLimitWorker(_SlowSetupInner(setup_s=0.2, command_s=5.0, inner_timeout_s=limit), limit_s=limit)
    t0 = time.monotonic()
    with pytest.raises(R4.WorkerLimitHit):
        w.run_trial()
    assert time.monotonic() - t0 < limit + 0.5
