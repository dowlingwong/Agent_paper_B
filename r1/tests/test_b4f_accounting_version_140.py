"""compute/20261219-75 add. 140 F2 (Local -80 add. 47): the accounting version is recorded in every settlement,
including ``abort_active_unit`` (settled and unconfirmed) and the surviving controller's
``BudgetGuard.recover_dead_unit``. Tier-2 CPU; INACTIVE paths; no GPU, no launch, no contact, no spending.
Charges are unchanged; only the record is completed."""
from __future__ import annotations

import time as _real_time
import types
from pathlib import Path

import pytest

from r1.c3 import b4f_controller as BC
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_ladder as L
from r1.c3 import b4f_roster as RO
from r1.c3 import b4f_runner as BR

GIB = 1 << 30


class _Clock:
    def __init__(self, t: float):
        self.t = t

    def __call__(self) -> float:
        return self.t


def _runner(tmp_path: Path, clock: _Clock, *, exclusive: bool = False, version: str | None = None,
            released: bool = True):
    """As in test_b4f_clock_map_138 (add. 138), without the teardown clock jump."""
    roster = RO.build_roster(n=14)
    cid = sorted(roster["starts"], key=lambda r: r["order"])[0]["campaign_id"]
    kw = {}
    if exclusive:
        ctl = BC.Controller(tmp_path / "ctl", roster)
        kw = {"controller_link": ctl.unit_link(cid, ladder=L.make_ladder(_real_time.time(), 30579.0, 30604.0)),
              "exclusive_path": True}
    if version is not None:
        kw["accounting_version"] = version

    def release(u, r):
        return {"released": released}
    return BR.B4FUnitRunner(unit_id=cid, attempt_id=cid + "__a01", host="h", card="GPU-x",
                            attempt_root=tmp_path / "a", budget_state_path=tmp_path / "b.json",
                            storage_state_path=tmp_path / "s.json",
                            release_primary=release, release_fallback=release, clock=clock, **kw)


T138 = types.SimpleNamespace(_runner=_runner, _Clock=_Clock)


def _runner_admit(r) -> dict:
    """The runner's own admission (call site 2), so the admission evidence is the production one."""
    active = r.admit(host_free_bytes={"h": 20 * GIB}, host_free_entries={"h": 2_000_000}, now=100.0)
    if r.budget.deadman is not None:      # the fake clock jumps; the deadman thread must not race the test
        r.budget.deadman.stop()
    return active


@pytest.mark.parametrize("exclusive,version", [(False, BR.ACCOUNTING_V1), (False, BR.ACCOUNTING_V2_T1),
                                               (True, BR.ACCOUNTING_V2_T1)])
def test_runner_admission_evidence_carries_the_accounting_version(tmp_path, exclusive, version):
    r = T138._runner(tmp_path, T138._Clock(100.0), exclusive=exclusive,
                     version=None if exclusive else version)
    assert r.accounting_version == version
    _runner_admit(r)
    assert r.budget.state["active"]["evidence"]["accounting_version"] == version
    durable = G.B4FBudgetGuard(tmp_path / "b.json").state["active"]          # what a surviving controller reads
    assert durable["evidence"]["accounting_version"] == version


@pytest.mark.parametrize("exclusive", [False, True])
def test_abort_active_unit_settlement_records_the_version(tmp_path, exclusive):
    r = T138._runner(tmp_path, T138._Clock(100.0), exclusive=exclusive)
    _runner_admit(r)
    spent0 = float(r.budget.state["spent_card_seconds"])
    out = r.abort_active_unit("admission_failed_probe")
    assert out["released"] is True
    rec = out["settled"]
    assert rec["evidence"]["accounting_version"] == r.accounting_version
    # the charge is the guard's existing conservative charge for a stopped unit (default: the 3,660 card-s
    # bound; exclusive: the ladder charge bound), counted once; add. 140 does not change it
    bound = 30579.0 if exclusive else G.CHARGE_BOUND_CARD_SECONDS
    assert rec["charged_card_seconds"] == pytest.approx(bound)
    assert float(r.budget.state["spent_card_seconds"]) - spent0 == pytest.approx(bound)
    assert r.budget.state["units"][-1]["evidence"]["accounting_version"] == r.accounting_version


def test_abort_active_unit_unconfirmed_record_carries_the_version(tmp_path):
    r = T138._runner(tmp_path, T138._Clock(100.0), version=BR.ACCOUNTING_V2_T1, released=False)
    _runner_admit(r)
    out = r.abort_active_unit("stop_probe")
    assert out["released"] is False and out["settled"] is None
    assert out["accounting_version"] == BR.ACCOUNTING_V2_T1
    assert out["charge_bound"]["charge_bound_card_seconds"] == pytest.approx(G.CHARGE_BOUND_CARD_SECONDS)


def _guard_with_active(path: Path, evidence: dict | None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    g = G.B4FBudgetGuard(path, deadman_primary_release=lambda u, r: {},
                         deadman_fallback_release=lambda u, r: {}, clock=lambda: 0.0)
    g.admit("u", ["GPU-x"], 0.0, evidence=evidence)
    g.deadman.stop()
    g._save()


@pytest.mark.parametrize("admitted,passed,expect,source,conflict", [
    (BR.ACCOUNTING_V2_T1, None, BR.ACCOUNTING_V2_T1, "admission", False),
    (BR.ACCOUNTING_V2_T1, BR.ACCOUNTING_V2_T1, BR.ACCOUNTING_V2_T1, "admission", False),
    (BR.ACCOUNTING_V2_T1, BR.ACCOUNTING_V1, BR.ACCOUNTING_V2_T1, "admission", True),
    (None, BR.ACCOUNTING_V2_T1, BR.ACCOUNTING_V2_T1, "recovery_caller", False),
    (None, None, None, "unrecorded", False),
])
def test_recover_dead_unit_records_the_version(tmp_path, admitted, passed, expect, source, conflict):
    path = tmp_path / "g" / "budget.json"
    _guard_with_active(path, {"attempt_id": "a"} if admitted is None else {"accounting_version": admitted})
    g2 = G.B4FBudgetGuard(path)                                              # the unit process is gone
    wall0 = g2.state["active"]["started_at_wall"]
    res = g2.recover_dead_unit("u", cause="parent_loss", release_confirmed_at=wall0 + 7.0,
                               accounting_version=passed)
    ev = res["settlement"]["evidence"]
    assert "accounting_version" in ev and ev["accounting_version"] == expect
    assert ev["accounting_version_source"] == source
    assert ("accounting_version_conflict" in ev) is conflict
    assert ev["recovery_charge_basis"] == "through_confirmed_release"
    assert res["settlement"]["charged_card_seconds"] == pytest.approx(7.0)    # charge unchanged (probe P9)
    durable = G.B4FBudgetGuard(path).state["units"][-1]["evidence"]
    assert durable["accounting_version"] == expect


def test_recover_dead_unit_unconfirmed_release_records_version_and_bound_basis(tmp_path):
    path = tmp_path / "g" / "budget.json"
    _guard_with_active(path, {"accounting_version": BR.ACCOUNTING_V2_T1})
    res = G.B4FBudgetGuard(path).recover_dead_unit("u", cause="parent_loss")
    ev = res["settlement"]["evidence"]
    assert ev["accounting_version"] == BR.ACCOUNTING_V2_T1
    assert ev["recovery_charge_basis"] == "charge_bound_release_unconfirmed"
    assert res["settlement"]["uncertain"] is True
    assert res["settlement"]["charged_card_seconds"] == pytest.approx(G.CHARGE_BOUND_CARD_SECONDS)
