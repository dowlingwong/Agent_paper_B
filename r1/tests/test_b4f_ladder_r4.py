"""§4F ladder r4 (compute/20261219-75 add. 129; Science ladder r4 items 1, 2, 4-6). Tier-2 CPU; loopback
only; no GPU, no launch, no contact, no spending. Everything tested here is INACTIVE on every launch path.

* item 1: release table (worst-case release ends at F), measured bounds, start-up fit;
* item 2: the ladder's held-card ceiling wired into the budget guard (admission, reservation, watchdog,
  unconfirmed-release charge); the default U_max = 3,600 card-s path is unchanged;
* item 4: durable guard state (fsync), recovery of a dead unit's active admission and charge by the
  controller, confirmed-empty process group on a cut, late invalidation of a closed span, the exclusive path
  (controller required, D18 unreachable, analysis only through authenticated finalizations);
* item 5: the affordable N and its roster digest.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_controller as BC
from r1.c3 import b4f_durable as D
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_ladder as L
from r1.c3 import b4f_roster as R

REPO = Path(__file__).resolve().parents[2]
OUT = os.environ.get("B4F_TIMING_FIXTURE_OUT")
PLANS = {"x1.00": (24464.0, 24489.0), "x1.25": (30579.0, 30604.0)}


def _out(name, doc):
    if OUT:
        Path(OUT).mkdir(parents=True, exist_ok=True)
        Path(OUT, f"c129_{name}.json").write_text(json.dumps(doc, indent=1, sort_keys=True, default=str))


def _env():
    return {"PYTHONPATH": str(REPO), "PYTHONDONTWRITEBYTECODE": "1"}


def _stub(root, cid, mode, *extra):
    return [sys.executable, "-B", "-m", "r1.tests.b4f_unit_stub", str(root), cid, mode, *map(str, extra)]


def _cids(roster):
    return [r["campaign_id"] for r in sorted(roster["starts"], key=lambda r: r["order"])]


# ====================================================================== item 1
@pytest.mark.parametrize("plan", sorted(PLANS))
def test_release_table_worst_case_release_is_F(plan):
    T, Rr = PLANS[plan]
    lad = L.make_ladder(0.0, T, Rr)
    b = lad.bounds
    rows = lad.to_json()["deadlines"]
    assert lad.release_start == lad.audit_deadline + b.delta_s + b.S_s == lad.F - L.RELEASE_S
    assert lad.release_by == lad.F and rows["release_by"]["span_s"] == lad.F       # not F - delta
    assert lad.held_card_ceiling_s == lad.F - L.RELEASE_S - lad.t_acq
    assert lad.charge_bound_card_s == lad.F - lad.t_acq <= Rr
    _out(f"release_table_{plan}", lad.to_json())


def test_bounds_from_measurement_and_startup_fit():
    doc = {"schema": L.MEASUREMENT_SCHEMA, "A": {"worst_start_elapsed_s": 100.2},
           "S": {"max_s": 0.31}, "delta": {"max_s": 3.2}}
    b = L.bounds_from_measurement(doc)
    assert (b.A_s, b.S_s, b.delta_s) == (126.0, 1.0, 4.0)                          # A x1.25, ceilings
    with pytest.raises(L.LadderError):
        L.bounds_from_measurement({"schema": L.MEASUREMENT_SCHEMA, "A": {}, "S": {}, "delta": {}})
    lad = L.make_ladder(0.0, *PLANS["x1.25"])
    fit = L.startup_fit(lad, pace=1.25, acquisition_delay_s=4.0, startup_s=329.26)
    assert fit["margin_before_startup_s"] == pytest.approx(676.185, abs=1e-3) and fit["fits"]
    late = L.startup_fit(lad, pace=1.25, acquisition_delay_s=400.0, startup_s=329.26)
    assert late["acquisition_excess_s"] == 396.0 and not late["fits"]
    lad1 = L.make_ladder(0.0, *PLANS["x1.00"])
    assert L.startup_fit(lad1, pace=1.0, acquisition_delay_s=4.0, startup_s=0.0)["margin_before_startup_s"] \
        == pytest.approx(405.348, abs=1e-3)


# ====================================================================== item 2: the watchdog ceiling
def _guard(tmp_path, **kw):
    return G.B4FBudgetGuard(tmp_path / "budget.json", deadman_primary_release=lambda u, r: {"released": True},
                            deadman_fallback_release=lambda u, r: {"released": True}, clock=lambda: 0.0, **kw)


def _ceiling(plan="x1.25", t0=0.0):
    return G.LadderCeiling.from_ladder(L.make_ladder(t0, *PLANS[plan]))


def test_ladder_ceiling_replaces_umax_for_that_unit_only(tmp_path):
    c = _ceiling()
    assert c.ceiling_card_s == 30519.0 and c.charge_bound_card_s == 30579.0
    assert c.admission_reserve_gpu_s == 34264.0
    g = _guard(tmp_path)
    try:
        act = g.admit("u", ["GPU-x"], c.t_acq, ladder=c)
        assert act["ladder"]["ceiling_card_s"] == 30519.0
        assert g.state["outstanding_reserved_gpu_h"] == pytest.approx(30519.0 / 3600.0)
        # the 3,600 s watchdog no longer fires for this unit ...
        r1 = g.watchdog(c.t_acq + 3600.0, observed_card_seconds=3600.0, last_telemetry_at=c.t_acq + 3600.0)
        assert r1["action"] == "continue" and r1["deadline_card_seconds"] == 30519.0
        # ... the ladder ceiling does (release then bounded by 60 s: ends at F)
        r2 = g.watchdog(c.t_acq + 30519.0, observed_card_seconds=30519.0, last_telemetry_at=c.t_acq + 30519.0)
        assert r2["action"] == "budget_stop" and r2["reason"] == "held_card_seconds_deadline"
        bound = g.mark_release_unconfirmed("u")
        assert bound["charge_bound_card_seconds"] == 30579.0                         # F - t_acq, not 3,660
        rec = g.settle("u", actual_card_seconds=10.0, status="stopped")
        assert rec["charged_card_seconds"] == 30579.0
    finally:
        if g.deadman is not None:
            g.deadman.stop()
    _out("ladder_ceiling_guard", {"ceiling": c.to_json(), "watchdog_3600": r1, "watchdog_ceiling": {
        k: r2[k] for k in ("action", "reason", "card_seconds")}, "charged": rec["charged_card_seconds"]})


def test_default_path_keeps_umax_3600(tmp_path):
    g = _guard(tmp_path)
    try:
        g.admit("u", ["GPU-x"], 0.0)
        assert "ladder" not in g.state["active"] and g.state["outstanding_reserved_gpu_h"] == G.U_MAX_GPU_H
        r = g.watchdog(3600.0, observed_card_seconds=3600.0, last_telemetry_at=3600.0)
        assert r["action"] == "budget_stop" and r["deadline_card_seconds"] == 3600.0
        assert g.mark_release_unconfirmed("u")["charge_bound_card_seconds"] == G.CHARGE_BOUND_CARD_SECONDS
    finally:
        if g.deadman is not None:
            g.deadman.stop()


def test_ladder_admission_needs_the_ladder_reserve(tmp_path):
    c = _ceiling()
    g = _guard(tmp_path, cap_gpu_h=9.0)                    # 32,400 GPU-s < 34,264 reserve, > 2.0167 GPU-h
    assert g.can_admit()["admit"] is True                  # the default unit would still be admissible
    d = g.can_admit(c.ceiling_gpu_h, ladder=c)
    assert d["admit"] is False and d["reason"] == "insufficient_balance_for_U_max_R_H"
    with pytest.raises(G.B4FBudgetStop):
        g.admit("u", ["GPU-x"], 0.0, ladder=c)
    assert g.state["stopped"] and g.state["active"] is None


def test_ladder_ceiling_validation_and_late_admission(tmp_path):
    with pytest.raises(ValueError):
        G.LadderCeiling(t_acq=0.0, ceiling_card_s=100.0, charge_bound_card_s=100.0, admission_reserve_gpu_s=200.0,
                        F=104.0)
    c = _ceiling()
    g = _guard(tmp_path)
    try:
        g.admit("u", ["GPU-x"], c.t_acq + 100.0, ladder=c)  # admitted 100 s after the journaled acquisition
        assert G.B4FBudgetGuard._deadline_card_seconds(g.state["active"]) == 30419.0  # same absolute instant
    finally:
        if g.deadman is not None:
            g.deadman.stop()


def test_guard_state_writes_are_fsynced(tmp_path, monkeypatch):
    calls = []
    real = os.fsync
    monkeypatch.setattr(os, "fsync", lambda fd: (calls.append(fd), real(fd))[1])
    G._atomic_json(tmp_path / "s.json", {"a": 1})
    assert len(calls) == 2 and json.loads((tmp_path / "s.json").read_text()) == {"a": 1}   # file + directory


# ====================================================================== item 4: recovery, kill, late invalidation
def test_recover_dead_unit_charges_once_and_keeps_the_first_cause(tmp_path):
    c = _ceiling()
    g = _guard(tmp_path)
    g.admit("u", ["GPU-x"], 1000.0, ladder=c)
    g.observe(1500.0, observed_card_seconds=400.0, last_telemetry_at=1500.0)
    g._save()
    g.deadman.stop()
    # the unit process died here; a fresh guard object reads only the durable file
    g2 = G.B4FBudgetGuard(tmp_path / "budget.json")
    assert g2.state["active"]["unit_id"] == "u"
    wall0 = g2.state["active"]["started_at_wall"]
    res = g2.recover_dead_unit("u", cause="search_deadline", release_confirmed_at=wall0 + 600.0)
    assert res["recovered"] and res["settlement"]["charged_card_seconds"] == 600.0       # held to release
    assert res["settlement"]["scientific_outcome_assigned"] is False
    g3 = G.B4FBudgetGuard(tmp_path / "budget.json")
    assert g3.state["active"] is None and g3.state["first_stop_reason"] == "budget_stop_search_deadline"
    again = g3.recover_dead_unit("u", cause="parent_loss")
    assert again["recovered"] is False and again["already_settled"] is True
    assert g3.state["spent_card_seconds"] == 600.0                                       # charged once
    # unconfirmed release: the ladder charge bound
    (tmp_path / "b").mkdir(exist_ok=True)
    h = G.B4FBudgetGuard(tmp_path / "b" / "budget.json", deadman_primary_release=lambda u, r: {},
                         deadman_fallback_release=lambda u, r: {}, clock=lambda: 0.0)
    h.admit("v", ["GPU-x"], 0.0, ladder=c)
    h.deadman.stop()
    r = G.B4FBudgetGuard(tmp_path / "b" / "budget.json").recover_dead_unit("v", cause="parent_loss")
    assert r["settlement"]["charged_card_seconds"] == c.charge_bound_card_s and r["settlement"]["uncertain"]
    _out("recover_dead_unit", {"confirmed": res["settlement"]["charged_card_seconds"],
                               "unconfirmed": r["settlement"]["charged_card_seconds"]})


def test_controller_recovers_the_guard_of_a_hung_unit_once_even_after_restart(tmp_path):
    roster = R.build_roster(n=14)
    cids = _cids(roster)
    ctl = BC.Controller(tmp_path / "ctl", roster)
    guard_path = tmp_path / "guard" / "budget.json"
    guard_path.parent.mkdir()
    now = time.time()
    lad = L.Ladder(t0=now, T=60.0, R=85.0, t_acq=now, bounds=L.PROVISIONAL, F=now + 64.0,
                   hard_end=now + 85.0, audit_deadline=now + 40.0, search_deadline=now + 3.0)
    ctl.begin_span(0)
    res = ctl.supervise(cids[0], _stub(tmp_path / "ctl", cids[0], "guard_hung", guard_path), lad, env=_env(),
                        release=lambda cid, cause: {"released": True}, guard_state_path=guard_path)
    assert res["verdict"]["reason"] == "search_deadline" and res["kill"]["group_empty_confirmed"]
    st = G.B4FBudgetGuard(guard_path).state
    assert st["active"] is None and st["first_stop_reason"] == "budget_stop_search_deadline"
    charged = st["units"][-1]["charged_card_seconds"]
    assert 2.0 < charged < 30.0                                       # held until the confirmed release
    # a restarted controller (same journal) recovers nothing twice
    ctl2 = BC.Controller(tmp_path / "ctl", roster)
    rec = ctl2.recover_guard(cids[0], guard_path)
    assert rec["event"] == "guard_recovered" and BC.counts(ctl2.log.read()["records"])["guard_recovered"] == 1
    assert G.B4FBudgetGuard(guard_path).state["spent_card_seconds"] == charged
    _out("controller_guard_recovery", {"charged_card_seconds": charged, "kill": res["kill"],
                                       "delta_measured_s": res["delta_measured_s"]})


def test_term_ignoring_child_is_killed_and_the_group_confirmed_empty(tmp_path):
    roster = R.build_roster(n=14)
    cids = _cids(roster)
    root = tmp_path / "ctl"
    ctl = BC.Controller(root, roster)
    now = time.time()
    lad = L.Ladder(t0=now, T=60.0, R=85.0, t_acq=now, bounds=L.PROVISIONAL, F=now + 64.0,
                   hard_end=now + 85.0, audit_deadline=now + 40.0, search_deadline=now + 2.0)
    ctl.begin_span(0)
    res = ctl.supervise(cids[0], _stub(root, cids[0], "term_ignoring_child"), lad, env=_env())
    pid = int((root / "child.pid").read_text())
    with pytest.raises(ProcessLookupError):
        for _ in range(50):
            os.kill(pid, 0)
            time.sleep(0.1)
    assert res["kill"]["escalated"] and res["kill"]["group_empty_confirmed"]
    assert res["delta_measured_s"] < L.DELTA_PROVISIONAL_S
    _out("term_ignoring_child", {"kill": res["kill"], "delta_measured_s": res["delta_measured_s"]})


def _two_span_controller(tmp_path):
    roster = R.build_roster(n=14)
    cids = _cids(roster)
    spans = [cids[:2], cids[2:]]
    ctl = BC.Controller(tmp_path, roster, spans=spans)
    far = L.make_ladder(time.time(), 30579.0, 30604.0)
    ctl.begin_span(0)
    for cid in spans[0]:
        ctl.supervise(cid, _stub(tmp_path, cid, "ok"), far, env=_env())
    closed = ctl.close_span(0)
    return roster, cids, spans, ctl, closed


def test_late_span_invalidation_revokes_earlier_finalizations(tmp_path):
    roster, cids, spans, ctl, closed = _two_span_controller(tmp_path)
    assert closed["valid"] and set(ctl.finalizations()) == set(spans[0])
    begun = ctl._has("span_begin", span=0)["t"]
    with pytest.raises(BC.ControllerError):
        ctl.late_span_invalidation(0, "co_tenant_on_bound_card", onset_t=closed["t"] + 100.0)   # onset outside
    with pytest.raises(BC.ControllerError):
        ctl.late_span_invalidation(0, "parent_loss", onset_t=begun + 0.01)                      # not span scope
    rec = ctl.late_span_invalidation(0, "co_tenant_on_bound_card", onset_t=begun + 0.01,
                                     detail={"evidence": "independent occupancy record"})
    again = ctl.late_span_invalidation(0, "co_tenant_on_bound_card", onset_t=begun + 0.01)
    assert rec["event"] == "span_invalid" and again["seq"] == rec["seq"]
    st = ctl.state()
    assert ctl.finalizations() == {} and st["campaign_stopped"]
    assert BC.counts(ctl.log.read()["records"])["finalization_revoked"] == 2
    records = ctl.audit_records({})
    assert [r["campaign_id"] for r in records] == cids
    assert all(a["status"] == "MISSING" for r in records for a in r["arms"].values())
    assert sorted(st["not_run"]) == sorted(spans[1])
    with pytest.raises(BC.CampaignStopped):
        ctl.begin_span(1)
    _out("late_span_invalidation", {"events": BC.counts(ctl.log.read()["records"]),
                                    "first_cause": st["first_cause"]})


def test_scope_table_spellings_after_prefix_strip():
    assert BC.scope_of("budget_stop_overrun_attempt") == "unit"
    assert BC.scope_of("budget_stop_interrupted") == "unit" and BC.scope_of("budget_stop_stopped") == "unit"
    assert BC.scope_of("budget_stop_independent_deadman_release") == "unit"
    assert BC.scope_of("something_new") == "span"


# ====================================================================== item 4: the exclusive path
@pytest.fixture()
def exclusive(monkeypatch):
    from r1.tests import test_b4f_timing_fixtures as T

    def run(tmp_path, plan, **kw):
        roster = R.build_roster(n=14)
        ctl = BC.Controller(tmp_path / "ctl", roster)
        lad = L.make_ladder(time.time(), 30579.0, 30604.0)
        real = T.BR.B4FUnitRunner
        made = []

        class Exclusive(real):
            def __init__(self, *a, **k):
                k["controller_link"] = ctl.unit_link(k["unit_id"], ladder=lad)
                k["exclusive_path"] = True
                super().__init__(*a, **k)
                made.append(self)
        monkeypatch.setattr(T.BR, "B4FUnitRunner", Exclusive)
        try:
            fp = T.run_unit(tmp_path, plan, **kw)
        finally:
            monkeypatch.setattr(T.BR, "B4FUnitRunner", real)
        cid = _cids(roster)[0]
        ctl.begin_span(0)
        ctl.finalize_start(cid)
        closed = ctl.close_span(0)
        return ctl, cid, fp, closed, made
    return run, T


def test_exclusive_path_requires_the_controller_with_a_ladder(tmp_path):
    from r1.c3 import b4f_runner as BR
    with pytest.raises(BR.B4FRunnerError, match="exclusive path requires"):
        BR.B4FUnitRunner(unit_id="u", attempt_id="u__a01", host="h", card="GPU-x", attempt_root=tmp_path / "a",
                         budget_state_path=tmp_path / "b.json", storage_state_path=tmp_path / "s.json",
                         release_primary=lambda u, r: {}, release_fallback=lambda u, r: {},
                         exclusive_path=True)


def test_exclusive_path_isolated_failure_never_stops_the_stage_d18(tmp_path, exclusive):
    run, T = exclusive
    ctl, cid, fp, closed, made = run(tmp_path, {}, sidecar={"K": {"loader": T._OOMOnce(3)}})
    assert made and made[0].exclusive_path
    assert fp["unit_status"] == "interrupted" and fp["budget_stop_reason"] is None       # D18 not reached
    budget = json.loads(Path(made[0].budget.state_path).read_text())
    assert budget["stopped"] is False and budget["units"][-1]["evidence"] is not None
    assert closed["valid"] is True and cid in ctl.finalizations()
    admitted = next(e for e in budget["events"] if e["event"] == "admitted")
    assert 30000.0 < admitted["deadline_card_seconds"] <= 30519.0                        # ladder ceiling
    _out("exclusive_isolated_failure", {"unit_status": fp["unit_status"], "budget_stopped": budget["stopped"],
                                        "deadline_card_seconds": admitted["deadline_card_seconds"]})


def test_exclusive_analysis_scores_only_authenticated_unrevoked_starts(tmp_path):
    roster, cids, spans, ctl, closed = _two_span_controller(tmp_path)
    fins = ctl.finalizations()
    assert set(fins) == set(spans[0]) and set(ctl.settlements()) == set(spans[0])
    begun = ctl._has("span_begin", span=0)["t"]
    ctl.late_span_invalidation(0, "occupancy_invalid", onset_t=begun + 0.01)
    assert ctl.finalizations() == {} and ctl.settlements() == {}


# ====================================================================== item 5: affordable N
def test_affordable_n_and_roster_digest():
    cap = 260.0 * 3600.0
    lad = L.make_ladder(0.0, *PLANS["x1.25"])
    reserve = lad.to_json()["admission_reserve_gpu_s"]
    a = L.affordable_n(cap, worst_charge_per_start_s=PLANS["x1.25"][1], admission_reserve_s=reserve, tasks=7)
    assert a["N"] == 28 and a["per_task"] == 4 and a["last_admission_balance_gpu_s"] >= reserve
    lad1 = L.make_ladder(0.0, *PLANS["x1.00"])
    b = L.affordable_n(cap, worst_charge_per_start_s=PLANS["x1.00"][1],
                       admission_reserve_s=lad1.to_json()["admission_reserve_gpu_s"], tasks=7)
    assert b["N"] == 28                                     # 35 would be affordable but odd per task
    roster = R.build_roster(n=28, order_rule=R.ORDER_RULE_PAIRED)
    check = R.check_order_rule(roster)
    by_task = {}
    for row in roster["starts"]:
        by_task.setdefault(row["task"], []).append(row)
    for task, rows in by_task.items():
        pos = {arm: [] for arm in R.ARMS}
        for row in rows:
            for i, arm in enumerate(row["arm_order"]):
                pos[arm].append(i)
        assert len(rows) == 4 and all(sum(v) / len(v) == 1.5 for v in pos.values())
        kp = sum(1 for row in rows if row["arm_order"].index("K") < row["arm_order"].index("P"))
        assert kp == 2
    assert roster["roster_sha256"] == check["roster_sha256"]
    _out("affordable_n", {"x1.25": a, "x1.00": b, "roster_sha256": roster["roster_sha256"],
                          "order_rule": R.ORDER_RULE_PAIRED})


# ====================================================================== add. 130 (Local -80 add. 45 findings)
@pytest.mark.parametrize("plan", sorted(PLANS))
def test_c130_L1_settle_cut_is_B_plus_release_plus_S_and_confirmed_by_F(plan):
    T, Rr = PLANS[plan]
    lad = L.make_ladder(0.0, T, Rr)
    b = lad.bounds
    assert lad.settle_cut == lad.audit_deadline + L.RELEASE_S + b.S_s == lad.F - b.delta_s
    assert L.decide(lad, lad.settle_cut - 1e-3, "settle")["action"] == "continue"
    cut = L.decide(lad, lad.settle_cut, "settle")
    assert cut["action"] == "cut" and cut["reason"] == "settlement_deadline"
    assert lad.settle_cut + b.delta_s == lad.F == lad.release_by          # a settle cut is confirmed by F
    assert lad.to_json()["deadlines"]["settle_cut"]["span_s"] == lad.F - b.delta_s
    _out(f"settle_cut_{plan}", lad.to_json()["deadlines"])


def test_c130_C6_audit_guard_refuses_every_fit_after_the_cap_overrun(tmp_path):
    audit = G.B4FAuditGuard(tmp_path / "audit.json")
    uid = "digits_mlp__s11300001__a01"
    audit.admit_unit(uid, 100.0, seeds=list(range(11400001, 11400011)))
    audit.charge_fit(uid, cpu_seconds=1.0)
    remaining_s = audit._remaining_cpu_h() * 3600.0
    audit.state["charged_cpu_h"] = float(audit.state["charged_cpu_h"]) + (remaining_s - 2.0) / 3600.0
    before = (audit.state["fits_used"], audit.state["actual_cpu_h"])
    with pytest.raises(G.B4FBudgetStop, match="cap overrun"):
        audit.charge_fit(uid, cpu_seconds=5.0)
    assert audit.state["stopped"] and audit.state["stop_reason"] == "audit_stop_cap_overrun"
    fit = audit.state["units"][uid]["fits"][-1]
    assert fit["overrun_clamped"] and fit["cpu_seconds"] == 5.0 and abs(fit["charged_cpu_seconds"] - 2.0) < 1e-6
    assert audit.state["fits_used"] == before[0] + 1                       # the crossing fit is recorded
    for _ in range(3):
        with pytest.raises(G.B4FBudgetStop, match="fit refused"):
            audit.charge_fit(uid, cpu_seconds=1.0)
    assert audit.state["fits_used"] == before[0] + 1                       # no later fit charged 0
    reloaded = G.B4FAuditGuard(tmp_path / "audit.json")
    assert reloaded.state["stopped"] and reloaded.state["stop_reason"] == "audit_stop_cap_overrun"
    assert BC.scope_of("audit_stop_cap_overrun") == "unit"


def test_c130_D1_damaged_unit_journal_cuts_the_start_instead_of_crashing(tmp_path):
    roster = R.build_roster(n=14)
    cid = _cids(roster)[0]
    ctl = BC.Controller(tmp_path, roster)
    ctl.begin_span(0)
    p = ctl.start_root(cid) / "unit.jsonl"
    p.parent.mkdir(parents=True)
    p.write_text('{"schema":"b4f_durable_log/v1","log":"b4f_unit","seq":0,"prev":"' + "0" * 64
                 + '","event":"begin","t":Infinity,"digest":"x"}\n')
    cut = ctl.finalize_start(cid)
    assert cut["event"] == "cut" and cut["first_cause"] in ("uncertain_impact", "absent_audit")
    assert "uncertain_impact" in cut["causes"]


def test_c130_G1_every_guard_write_is_fsynced(tmp_path, monkeypatch):
    calls = []
    real = os.fsync
    monkeypatch.setattr(os, "fsync", lambda fd: (calls.append(fd), real(fd))[1])
    guard = G.B4FBudgetGuard(tmp_path / "budget.json")
    before = len(calls)
    guard.persist_stop_before_release("u1", "fixture")
    assert len(calls) - before >= 2                                        # file and directory
    audit = G.B4FAuditGuard(tmp_path / "audit.json")
    before = len(calls)
    audit.admit_unit("u__a01", 100.0, seeds=list(range(11400001, 11400011)))
    assert len(calls) - before >= 4                                        # consumption record + state


# ====================================================================== item 3: prompt admission on build 7a946565
def _harness_transport_retry():
    import importlib.util
    root = os.environ.get("AR_HARNESS_ROOT")
    if not root:
        pytest.fail("AR_HARNESS_ROOT (pinned harness 9bb41680 checkout) is required for this test")
    path = Path(root, "src", "autoresearch", "llm", "transport_retry.py")
    spec = importlib.util.spec_from_file_location("_c129_transport_retry", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses resolve their module through sys.modules
    spec.loader.exec_module(mod)
    return mod


def test_over_context_prompt_refusal_ends_the_arm_as_an_unclassified_scientific_stop():
    """llama-server 620d2225c (executable 7a946565) refuses a prompt of n_ctx tokens or more with HTTP 400
    ``exceed_context_size_error``; there is no prompt truncation (ctx_shift off: the bound argv has no
    --context-shift). This pins how that refusal is accounted from the harness to the controller."""
    from r1.c3 import a4_campaign_runner as R4
    from r1.c3 import b4f_runner as BR
    TR = _harness_transport_retry()

    class BadRequestError(Exception):  # the OpenAI SDK's class name and status attribute
        status_code = 400

    exc = BadRequestError("Error code: 400 - {'error': {'code': 400, 'message': 'request (40000 tokens) "
                          "exceeds the available context size (32768 tokens), try increasing it', "
                          "'type': 'exceed_context_size_error'}}")
    # the harness: one attempt, non-retryable, re-raised with the attempt log (-> llm_call_failed event)
    sends = []

    def call():
        sends.append(1)
        raise exc

    with pytest.raises(BadRequestError) as info:
        TR.invoke_with_retry(call, TR.DEFAULT_POLICY)
    assert TR.classify_transport_error(exc) is None and len(sends) == 1
    attempts = info.value.llm_call_attempts
    assert [a["error_class"] for a in attempts] == ["non_retryable"]
    # the executor: not a transport loss, so a STOP with the default unclassified scientific class
    assert R4.classify_proposer_transport_loss(info.value) is None
    stop_class = R4.classify_stop_class(f"{type(exc).__name__}: {exc}", info.value)
    assert stop_class == R4.DEFAULT_UNCLASSIFIED_STOP_CLASS == "unclassified_scientific"
    term = {"status": "STOP", "stop_class": stop_class, "error": "BadRequestError"}
    cause = BR._arm_cause(term)
    assert cause == "invalid_search_terminal" and BC.incident_scope(cause, {}) == "arm"
    # a length stop (context exhausted while generating) is HTTP 200 + finish_reason "length": option (b),
    # an invalid call charged and kept; it is not an exception and never reaches this path.
    _out("prompt_admission_7a946565", {
        "server": {"refusal": "HTTP 400 exceed_context_size_error when prompt tokens >= n_ctx (32768)",
                   "truncation": "none (ctx_shift false by default; bound argv has no --context-shift)",
                   "generation_out_of_context": "finish_reason length (STOP_TYPE_LIMIT), truncated=true"},
        "harness": {"error_class": attempts[0]["error_class"], "sends": len(sends),
                    "event": "llm_call_failed (proposer_errors +1 in the fallback rule)"},
        "executor": {"status": "STOP", "stop_class": stop_class, "retry_allowed": False},
        "controller": {"cause": cause, "scope": "arm"}})
