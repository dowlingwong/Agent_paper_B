"""§4F clock-map ruling (compute/20261219-75 add. 138; Science 20261220-4f-clock-map-review). Tier-2 CPU; no GPU,
no launch, no contact, no spending. Everything changed here is INACTIVE on the default path.

T1 (prospective): an explicit accounting version. v1 (default path, every existing charge) = the pre-release
sample; v2-t1 = max(telemetry-inclusive sample, cards x (confirmed release - started_at)), both values and the
release evidence kept. Tests: exactly-once settlement including service teardown, telemetry dominance, a
release crossing the 3,600 card-s watchdog (charged, deadline not extended), conservative charges kept.

W1 (unchanged code, documented): the inner LocalWorker timeout is a shadowed safeguard. The outer 600 s clock
of ``_SearchLimitWorker`` classifies every call whose completion is not observed by the instant of expiry as
``WorkerLimitHit`` (arm STOP ``limit_hit``): just before, at and after expiry, with delayed parent handling and a
competing completion. A controlled parent clock and waitpid view make the instants exact.
"""
from __future__ import annotations

import os as _real_os
import time as _real_time
import types
from pathlib import Path

import pytest

from r1.c3 import a4_campaign_runner as R4
from r1.c3 import b4f_controller as BC
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_ladder as L
from r1.c3 import b4f_roster as RO
from r1.c3 import b4f_runner as BR


# ----------------------------------------------------------------------------------------------- T1
class _Clock:
    def __init__(self, t: float):
        self.t = t

    def __call__(self) -> float:
        return self.t


def _runner(tmp_path: Path, clock: _Clock, *, exclusive: bool = False, version: str | None = None,
            teardown_to: float | None = None, released: bool = True):
    roster = RO.build_roster(n=14)
    cid = sorted(roster["starts"], key=lambda r: r["order"])[0]["campaign_id"]
    kw = {}
    if exclusive:
        ctl = BC.Controller(tmp_path / "ctl", roster)
        kw = {"controller_link": ctl.unit_link(cid, ladder=L.make_ladder(_real_time.time(), 30579.0, 30604.0)),
              "exclusive_path": True}
    if version is not None:
        kw["accounting_version"] = version
    calls = []

    def release(u, r):
        # service teardown happens inside the release callback: the clock runs until the release is confirmed
        calls.append((u, r))
        if teardown_to is not None:
            clock.t = teardown_to
        return {"released": released}
    r = BR.B4FUnitRunner(unit_id=cid, attempt_id=cid + "__a01", host="h", card="GPU-x",
                         attempt_root=tmp_path / "a", budget_state_path=tmp_path / "b.json",
                         storage_state_path=tmp_path / "s.json",
                         release_primary=release, release_fallback=release, clock=clock, **kw)
    r._t138_release_calls = calls
    return r


def _admit(r, tmp_path: Path) -> None:
    (tmp_path / "launch").mkdir(parents=True, exist_ok=True)
    assert r.budget.reconcile_attempt_directories([str(tmp_path / "launch")],
                                                  exclude_paths=(r.attempt_root,))["reconciled"]
    r.budget.admit(r.unit_id, [r.card], 100.0, ladder=r.ladder_ceiling(100.0))
    r.admitted = True
    if r.budget.deadman is not None:      # the fake clock jumps; the deadman thread must not race the test
        r.budget.deadman.stop()


def test_accounting_versions_default_v1_exclusive_v2_and_refusals(tmp_path):
    assert BR.ACCOUNTING_VERSIONS == (BR.ACCOUNTING_V1, BR.ACCOUNTING_V2_T1)
    assert _runner(tmp_path / "d", _Clock(100.0)).accounting_version == BR.ACCOUNTING_V1
    assert _runner(tmp_path / "x", _Clock(100.0), exclusive=True).accounting_version == BR.ACCOUNTING_V2_T1
    with pytest.raises(BR.B4FRunnerError, match="exclusive path charges through"):
        _runner(tmp_path / "y", _Clock(100.0), exclusive=True, version=BR.ACCOUNTING_V1)
    with pytest.raises(BR.B4FRunnerError, match="unknown accounting_version"):
        _runner(tmp_path / "z", _Clock(100.0), version="v3")


@pytest.mark.parametrize("version,expected", [(None, 2.0), ("v2", 4.5)])
def test_t1_default_path_v1_unchanged_and_v2_charges_service_teardown_exactly_once(tmp_path, version, expected):
    clock = _Clock(100.0)
    v = BR.ACCOUNTING_V2_T1 if version == "v2" else None
    r = _runner(tmp_path, clock, version=v, teardown_to=104.5)
    _admit(r, tmp_path)
    clock.t = 102.0                                          # the caller's pre-release sample: 2.0 card-s
    spent0 = float(r.budget.state["spent_card_seconds"])
    rec = r.settle(status="complete", actual_card_seconds=2.0)
    assert len(r._t138_release_calls) == 1                   # the teardown ran once, inside the release
    assert rec["status"] == "complete" and not rec["uncertain"]
    assert rec["charged_card_seconds"] == pytest.approx(expected)
    assert float(r.budget.state["spent_card_seconds"]) - spent0 == pytest.approx(expected)
    assert [u["unit_id"] for u in r.budget.state["units"]] == [r.unit_id]
    assert rec["evidence"]["accounting_version"] == (v or BR.ACCOUNTING_V1)
    assert rec["evidence"]["release_result"]["released"] is True
    if v is None:
        assert "t1_release_charge" not in rec["evidence"]    # every existing (v1) charge stays as it is
    else:
        t1 = rec["evidence"]["t1_release_charge"]
        assert t1["sampled_card_seconds"] == 2.0 and t1["through_release_card_seconds"] == pytest.approx(4.5)
        assert t1["started_at"] == 100.0 and t1["release_confirmed_at"] == 104.5
        assert t1["charged_basis"] == "through_release"
    # exactly once: a second settlement is refused and charges nothing
    with pytest.raises(ValueError, match="not active"):
        r.budget.settle(r.unit_id, actual_card_seconds=1.0)
    assert float(r.budget.state["spent_card_seconds"]) - spent0 == pytest.approx(expected)
    assert len(r.budget.state["units"]) == 1


def test_t1_telemetry_dominance_keeps_both_values(tmp_path):
    clock = _Clock(100.0)
    r = _runner(tmp_path, clock, version=BR.ACCOUNTING_V2_T1, teardown_to=104.5)
    _admit(r, tmp_path)
    clock.t = 102.0
    rec = r.settle(status="complete", actual_card_seconds=10.0)   # telemetry above the wall interval
    assert rec["charged_card_seconds"] == pytest.approx(10.0)
    t1 = rec["evidence"]["t1_release_charge"]
    assert t1["sampled_card_seconds"] == 10.0 and t1["through_release_card_seconds"] == pytest.approx(4.5)
    assert t1["charged_basis"] == "telemetry_sample"
    assert "charged_through_release" not in rec["evidence"]


def test_t1_release_crossing_the_watchdog_is_charged_and_does_not_extend_it(tmp_path):
    clock = _Clock(100.0)
    r = _runner(tmp_path, clock, version=BR.ACCOUNTING_V2_T1, teardown_to=100.0 + 3630.0)
    _admit(r, tmp_path)
    active = r.budget.state["active"]
    assert G.B4FBudgetGuard._deadline_card_seconds(active) == G.UNIT_DEADLINE_CARD_SECONDS == 3600.0
    assert G.CHARGE_BOUND_CARD_SECONDS == pytest.approx(3660.0)
    clock.t = 100.0 + 3590.0                                 # sampled before the deadline
    assert r.clock_state()["held_card"]["deadline_card_seconds"] == 3600.0    # v2 does not move it
    assert r.clock_state()["accounting_version"] == BR.ACCOUNTING_V2_T1
    rec = r.settle(status="complete", actual_card_seconds=3590.0)
    assert rec["charged_card_seconds"] == pytest.approx(3630.0)    # crossing charged, not forgiven
    assert rec["evidence"]["t1_release_charge"]["through_release_card_seconds"] == pytest.approx(3630.0)


def test_t1_conservative_charges_kept_for_unconfirmed_and_uncertain(tmp_path):
    # unconfirmed release: no settlement, the callback-independent bound, version recorded
    clock = _Clock(100.0)
    r = _runner(tmp_path / "u", clock, version=BR.ACCOUNTING_V2_T1, teardown_to=104.5, released=False)
    _admit(r, tmp_path / "u")
    clock.t = 102.0
    rec = r.settle(status="complete", actual_card_seconds=2.0)
    assert rec["settled"] is None and rec["released"] is False
    assert rec["accounting_version"] == BR.ACCOUNTING_V2_T1
    assert rec["charge_bound_card_seconds"] == pytest.approx(G.CHARGE_BOUND_CARD_SECONDS)
    # uncertain unit (deadline triggered): charged at least the bound, never lowered by v2-t1
    clock2 = _Clock(100.0)
    r2 = _runner(tmp_path / "c", clock2, version=BR.ACCOUNTING_V2_T1, teardown_to=104.5)
    _admit(r2, tmp_path / "c")
    r2.budget.state["active"]["deadline_triggered"] = True
    clock2.t = 102.0
    rec2 = r2.settle(status="stopped", actual_card_seconds=2.0)
    assert rec2["uncertain"] is True and rec2["outcome"] is None
    assert rec2["charged_card_seconds"] >= G.CHARGE_BOUND_CARD_SECONDS - 1e-6


# ----------------------------------------------------------------------------------------------- W1
class _ParentView:
    """A controlled parent clock and waitpid view for ``_SearchLimitWorker`` (the forked child is real).

    ``monotonic`` returns ``before`` until the parent has seen the child's exit (or, when ``delay`` is set,
    until the real exit happened), then ``after``. With ``delay`` the parent's waitpid hides the exit, as a
    parent busy elsewhere would, so the expiry check runs first."""

    def __init__(self, *, before: float, after: float, delay: bool = False):
        self.before, self.after, self.delay = before, after, delay
        self.exit_happened = False
        self.exit_seen = False
        self.time = types.SimpleNamespace(monotonic=self.monotonic, sleep=_real_time.sleep, time=_real_time.time)
        view = self

        class _Os:
            def __getattr__(self, name):
                return getattr(_real_os, name)

            @staticmethod
            def waitpid(pid, flags):
                if view.exit_happened and view.delay:
                    return 0, 0
                done, status = _real_os.waitpid(pid, flags)
                if done == pid:
                    view.exit_happened = True
                    if view.delay:
                        return 0, 0
                    view.exit_seen = True
                return done, status
        self.os = _Os()

    def monotonic(self) -> float:
        return self.after if (self.exit_seen or (self.delay and self.exit_happened)) else self.before


class _Inner:
    def __init__(self, outcome: str):
        self.outcome = outcome

    def run_trial(self):
        if self.outcome == "raise":
            raise RuntimeError("late failure")
        return self.outcome            # "ok" or "failed_trial_inner_timeout" (what LocalWorker returns)


def _call(monkeypatch, view: _ParentView, outcome: str, limit: float = 600.0):
    monkeypatch.setattr(R4, "time", view.time)
    monkeypatch.setattr(R4, "os", view.os)
    return R4._SearchLimitWorker(_Inner(outcome), limit_s=limit).run_trial()


def test_w1_completion_observed_just_before_expiry_is_on_time(monkeypatch):
    assert _call(monkeypatch, _ParentView(before=0.0, after=599.999), "ok") == "ok"


def test_w1_completion_observed_at_the_instant_of_expiry_is_on_time(monkeypatch):
    # boundary: the parent's expiry is `now >= started + limit` when NOT done; an exit observed by that
    # instant has elapsed == limit, which is not "> limit", so it is on time (documented, unchanged).
    assert _call(monkeypatch, _ParentView(before=0.0, after=600.0), "ok") == "ok"


@pytest.mark.parametrize("outcome", ["ok", "failed_trial_inner_timeout", "raise"])
def test_w1_completion_observed_after_expiry_is_a_stop(monkeypatch, outcome):
    # competing completion: the child finished and wrote its result, but the parent observes the exit
    # after the deadline. A late success, a late inner-timeout failed trial and a late exception all STOP.
    with pytest.raises(R4.WorkerLimitHit, match="exceeded 600s"):
        _call(monkeypatch, _ParentView(before=0.0, after=600.001), outcome)


@pytest.mark.parametrize("outcome", ["ok", "failed_trial_inner_timeout"])
def test_w1_delayed_parent_handling_cannot_turn_an_expired_call_into_a_result(monkeypatch, outcome):
    # the child exits; the parent is late (its waitpid does not see the exit) and reaches the expiry check
    # first: the call is classified WorkerLimitHit even though a result file exists (conservative).
    with pytest.raises(R4.WorkerLimitHit, match="exceeded 600s"):
        _call(monkeypatch, _ParentView(before=0.0, after=600.5, delay=True), outcome)


def test_w1_inner_timeout_is_shadowed_and_unchanged():
    # the inner LocalWorker safeguard is documented, not changed: the outer limit is the 600 s constant
    assert R4.SEARCH_RUN_LIMIT_S == 600.0
    assert R4._SearchLimitWorker(_Inner("ok"))._limit_s == 600.0
