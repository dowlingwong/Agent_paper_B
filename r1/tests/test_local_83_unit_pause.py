"""Local -83 batch 3 item 2: deadline, OOM and STOP through audit and settlement with a pause.

Part A (decision loop, fresh processes, production composition): a charged worker OOM (Compute's timing-fixture
OOM) at a fixed budget index, matched uninterrupted vs split before it, right after it, and around it.

Part B (unit level, durable guard state reloaded by a fresh guard object per segment, as a fresh process
would): what the pinned B4FBudgetGuard / B4FAuditGuard do when a start is split into segments. Every
B test is a description of current behaviour (the guards are Compute's, unchanged); where the behaviour breaks
the paused-run equivalence the test names the threat and the interface that would close it. CPU only.
"""
from __future__ import annotations

import json

import pytest

from r1.c3 import b4f_guards as G
from r1.tests import test_local_83_checkpoint as TC

UNIT = "digits_mlp__s11300001"
CARD = ["GPU-x"]


# =============================================================================================== A: OOM

@pytest.fixture(scope="module")
def oom_fulls(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("oomfull")
    return {arm: TC.full_run(tmp / arm, arm, oom_at=6) for arm in ("K", "L")}


@pytest.mark.parametrize("arm", ["K", "L"])
def test_oom_is_a_charged_failed_run_in_the_uninterrupted_control(oom_fulls, arm):
    out = oom_fulls[arm]["outcome"]
    d6 = [d for d in out["decisions"] if d["budget_index"] == 6]
    assert d6 and d6[0]["decision"] == "failed_invalid"
    assert out["limits"]["runs"] == out["w_final"]          # the OOM run is charged
    assert out["audit_eligible"] is True                       # a failed run is not a unit STOP


@pytest.mark.parametrize("arm", ["K", "L"])
@pytest.mark.parametrize("pauses", [[6], [7], [3, 6, 7]], ids=["before_oom", "after_oom", "around_oom"])
def test_oom_split_equals_uninterrupted(tmp_path, oom_fulls, arm, pauses):
    sp = TC.split_run(tmp_path, arm, pauses, seg_extra=[{"oom_at": 6}] * (len(pauses) + 1))
    TC.assert_matched(oom_fulls[arm], sp, f"b3_oom_{arm}_{'_'.join(map(str, pauses))}")


# =============================================================================================== B: guards

class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


def _guard(path, clock):
    return G.B4FBudgetGuard(path, clock=clock, deadman_primary_release=lambda u, r: {"released": True},
                            deadman_fallback_release=lambda u, r: {"released": True})


def _admit(g, now, ladder=None):
    g.admit(UNIT, CARD, now, ladder=ladder)
    if g.deadman is not None:
        g.deadman.stop()        # the fake clock jumps; the poller thread must not race the test


def _watch(g, now, held):
    return g.watchdog(now, observed_card_seconds=held, last_telemetry_at=now)


def _record(name, data):
    TC._record(f"b3_unit_{name}", data)


def test_b1_deadline_does_not_fire_across_a_pause_without_a_carried_allowance(tmp_path):
    """THREAT (I7): the 3,600 card-s unit deadline is per admission. A start split into segments is admitted
    again, so its deadline restarts: 3,000 + 3,590 = 6,590 held card-s without a trigger, where the
    uninterrupted start STOPs at 3,600."""
    c = Clock()
    g = _guard(tmp_path / "full.json", c)
    _admit(g, 0.0)
    assert _watch(g, 3000.0, 3000.0)["action"] == "continue"
    full = _watch(g, 3600.0, 3600.0)
    assert full["action"] != "continue" and g.state["stopped"]
    # split: pause after 3,000 card-s (the only non-STOP settlement is a 'complete' one), resume later
    c2 = Clock()
    g1 = _guard(tmp_path / "split.json", c2)
    _admit(g1, 0.0)
    assert _watch(g1, 3000.0, 3000.0)["action"] == "continue"
    g1.settle(UNIT, actual_card_seconds=3000.0, status="complete")
    c2.t = 5000.0
    g2 = _guard(tmp_path / "split.json", c2)            # fresh guard object on the durable state
    _admit(g2, 5000.0)
    seg2 = _watch(g2, 8590.0, 3590.0)
    _record("deadline_reset", {"uninterrupted": full, "split_second_segment": seg2,
                               "held_total_card_s": 3000.0 + 3590.0})
    assert seg2["action"] == "continue" and seg2["deadline_card_seconds"] == G.UNIT_DEADLINE_CARD_SECONDS


def test_b2_a_carried_remainder_through_the_ladder_ceiling_restores_the_deadline(tmp_path):
    """The existing LadderCeiling can carry the remainder (3,600 - 3,000 = 600 card-s) into the next segment's
    admission; the watchdog then fires at 3,600 held card-s in total, as uninterrupted. Interface I7 proposes
    this as an explicit carried_card_seconds argument fed from the checkpoint, not a hand-built ceiling."""
    c = Clock()
    g1 = _guard(tmp_path / "s.json", c)
    _admit(g1, 0.0)
    _watch(g1, 3000.0, 3000.0)
    g1.settle(UNIT, actual_card_seconds=3000.0, status="complete")
    c.t = 5000.0
    g2 = _guard(tmp_path / "s.json", c)
    remainder = G.UNIT_DEADLINE_CARD_SECONDS - 3000.0
    lad = G.LadderCeiling(t_acq=5000.0, ceiling_card_s=remainder,
                          charge_bound_card_s=remainder + G.RELEASE_RESERVE_CARD_SECONDS,
                          admission_reserve_gpu_s=remainder + G.RELEASE_RESERVE_CARD_SECONDS, F=5660.0)
    _admit(g2, 5000.0, ladder=lad)
    assert _watch(g2, 5599.0, 599.0)["action"] == "continue"
    hit = _watch(g2, 5600.0, 600.0)
    _record("deadline_carried", {"second_segment": hit})
    assert hit["action"] != "continue" and g2.state["stopped"]


def test_b3_a_pause_cannot_use_a_stop_status(tmp_path):
    """The runner's settle persists a guard-wide STOP for status 'interrupted'/'stopped' (b4f_runner.settle,
    call site 3), so a pause expressed that way ends the stage: the resume admission is refused. A pause
    needs its own settlement kind (I8)."""
    c = Clock()
    g1 = _guard(tmp_path / "s.json", c)
    _admit(g1, 0.0)
    g1.persist_stop_before_release(UNIT, "interrupted")      # what B4FUnitRunner.settle does first
    rec = g1.settle(UNIT, actual_card_seconds=1200.0, status="interrupted")
    assert rec["uncertain"] and rec["outcome"] is None
    g2 = _guard(tmp_path / "s.json", c)
    with pytest.raises(G.B4FBudgetStop):
        _admit(g2, 5000.0)


def test_b4_a_stop_before_the_pause_is_never_overridden_by_the_resume(tmp_path):
    c = Clock()
    g1 = _guard(tmp_path / "s.json", c)
    _admit(g1, 0.0)
    assert _watch(g1, 3600.0, 3600.0)["action"] != "continue"   # deadline STOP in segment 1
    g1.settle(UNIT, actual_card_seconds=3600.0, status="stopped")
    g2 = _guard(tmp_path / "s.json", c)
    with pytest.raises(G.B4FBudgetStop):
        _admit(g2, 5000.0)
    assert g2.state["stopped"] and "deadline" in str(g2.state["stop_reason"])


def test_b5_settlement_of_a_split_start_is_two_records_charged_once_each(tmp_path):
    """No double charge and no rewrite: each segment is charged its own held card-seconds once; the sum equals
    the uninterrupted charge plus the incremental release and re-acquisition (0 in this fixture: the fake
    clock does not advance between release and settle). The start then has two settlement records under one
    unit_id, both 'complete': a reader that takes one record per start would miscount (I8)."""
    c = Clock()
    gf = _guard(tmp_path / "f.json", c)
    _admit(gf, 0.0)
    full = gf.settle(UNIT, actual_card_seconds=2000.0, status="complete")
    c2 = Clock()
    g1 = _guard(tmp_path / "s.json", c2)
    _admit(g1, 0.0)
    r1 = g1.settle(UNIT, actual_card_seconds=1200.0, status="complete")
    before = json.dumps(g1.state["units"], sort_keys=True, default=str)
    c2.t = 5000.0
    g2 = _guard(tmp_path / "s.json", c2)
    _admit(g2, 5000.0)
    r2 = g2.settle(UNIT, actual_card_seconds=800.0, status="complete")
    units = g2.state["units"]
    _record("settlement_two_records", {"uninterrupted_charged": full["charged_card_seconds"],
                                       "segment_charges": [r1["charged_card_seconds"], r2["charged_card_seconds"]],
                                       "records_for_start": sum(u["unit_id"] == UNIT for u in units)})
    assert json.dumps(units[:1], sort_keys=True, default=str) == before     # segment 1 record not rewritten
    assert r1["charged_card_seconds"] + r2["charged_card_seconds"] == pytest.approx(full["charged_card_seconds"])
    assert sum(u["unit_id"] == UNIT for u in units) == 2
    assert g2.spent_gpu_h == pytest.approx(gf.spent_gpu_h)


def test_b6_audit_is_single_use_across_a_pause(tmp_path):
    """The audit of a start runs after its search; a resume cannot re-admit it. An audit admitted and not
    terminated is ambiguous (refused), and a terminated audit is a consumed single-use unit (refused): a
    duplicate resume never replays the audit. A pause inside the audit is not a decision boundary
    (b4f_checkpoint.check_boundary audit_in_progress, batch 1)."""
    seeds = list(range(1, G.AUDIT_K + 1))
    a1 = G.B4FAuditGuard(tmp_path / "audit.json")
    a1.admit_unit(UNIT, 0.0, seeds=seeds)
    a2 = G.B4FAuditGuard(tmp_path / "audit.json")          # resume while the audit is open
    with pytest.raises(G.B4FBudgetStop):
        a2.admit_unit(UNIT, 10.0, seeds=seeds)
    a1.settle_unit(UNIT, status="complete")
    a3 = G.B4FAuditGuard(tmp_path / "audit.json")          # duplicate resume after the audit ended
    with pytest.raises(G.B4FBudgetStop, match="single-use|refused"):
        a3.admit_unit(UNIT, 20.0, seeds=seeds)
