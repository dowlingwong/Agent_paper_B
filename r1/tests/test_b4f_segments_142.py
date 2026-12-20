"""compute/20261219-75 add. 142 step 1 (Science checkpoint ruling Q4/Q5/Q7, guard side; INACTIVE: no launch path
calls admit_segment or settles ``paused``). Tier-2 CPU; no GPU, no launch, no contact, no spending.

Q4: the 3,600 card-s unit allowance is carried across segments from the guard's own durable records; one
liability allowance per start (no renewed 60 s); tighter ladder remainder kept; original card and F kept;
too little remaining time refuses. Q5: ``paused`` is nonterminal (no STOP, no outcome, clean confirmed release
only); segments aggregate exactly once into one terminal disposition. Q7: a failed recovery records the first
cause as ``unit_stop``."""
from __future__ import annotations

import pytest

from r1.c3 import b4f_guards as G

UNIT, CARD = "b4f-start-01", ["GPU-x"]
CK = "c" * 64


class Clock:
    def __init__(self, t=0.0):
        self.t = t

    def __call__(self):
        return self.t


def _guard(path, clock):
    return G.B4FBudgetGuard(path, clock=clock, deadman_primary_release=lambda u, r: {"released": True},
                            deadman_fallback_release=lambda u, r: {"released": True})


def _stop_deadman(g):
    if g.deadman is not None:
        g.deadman.stop()        # the fake clock jumps; the poller thread must not race the test


def _watch(g, now, held):
    return g.watchdog(now, observed_card_seconds=held, last_telemetry_at=now)


def _pause_at(tmp_path, held=3000.0):
    c = Clock()
    g = _guard(tmp_path / "split.json", c)
    g.admit(UNIT, CARD, 0.0)
    _stop_deadman(g)
    assert _watch(g, held, held)["action"] == "continue"
    rec = g.settle(UNIT, actual_card_seconds=held, status="paused")
    return c, rec


def test_pause_is_a_nonterminal_segment_without_stop_or_outcome(tmp_path):
    _, rec = _pause_at(tmp_path)
    assert rec["status"] == "paused" and rec["kind"] == "segment" and rec["generation"] == 1
    assert rec["outcome"] is None and rec["scientific_outcome_assigned"] is False and rec["uncertain"] is False
    st = G.B4FBudgetGuard(tmp_path / "split.json").state
    assert st["stopped"] is False and st["active"] is None
    assert st["open_starts"][UNIT]["carried_card_s"] == 3000.0
    assert st["spent_card_seconds"] == 3000.0                                  # charged once


def test_carried_allowance_restores_the_3600_deadline_across_a_pause(tmp_path):
    # Local -83 B1: without a carry the split start held 6,590 card-s without a trigger
    c, _ = _pause_at(tmp_path)
    c.t = 5000.0
    g2 = _guard(tmp_path / "split.json", c)                                    # fresh process, durable state
    act = g2.admit_segment(UNIT, CARD, 5000.0, generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0)
    _stop_deadman(g2)
    assert act["carried"] == {"held_card_s": 3000.0, "charged_card_s": 3000.0}
    assert G.B4FBudgetGuard._deadline_card_seconds(act) == pytest.approx(600.0)
    assert G.B4FBudgetGuard._charge_bound_card_seconds(act) == pytest.approx(660.0)   # one 60 s, not renewed
    assert g2.state["outstanding_reserved_gpu_h"] == pytest.approx(600.0 / 3600.0)
    assert _watch(g2, 5590.0, 590.0)["action"] == "continue"
    stop = _watch(g2, 5600.0, 600.0)
    assert stop["action"] != "continue" and stop["deadline_card_seconds"] == pytest.approx(600.0)
    assert g2.state["stopped"]                                                 # 3,000 + 600 = 3,600 in total


def test_plain_admit_of_a_paused_start_is_refused(tmp_path):
    c, _ = _pause_at(tmp_path)
    g2 = _guard(tmp_path / "split.json", c)
    with pytest.raises(G.B4FBudgetStop, match="admit_segment only"):
        g2.admit(UNIT, CARD, 10.0)                                             # would renew 3,600 card-s


@pytest.mark.parametrize("kw,match", [
    ({"generation": 3}, "is not 2"),
    ({"generation": True}, "is not 2"),
    ({"held_cards": ["GPU-other"]}, "original card"),
    ({"checkpoint_sha256": "short"}, "checkpoint digest"),
    ({"carried_check_card_s": 2000.0}, "carried allowance mismatch"),
    ({"completion_need_card_s": 700.0}, "insufficient remaining allowance"),
    ({"completion_need_card_s": 0.0}, "must be finite"),
    ({"completion_need_card_s": float("nan")}, "must be finite"),
])
def test_segment_admission_refusals(tmp_path, kw, match):
    c, _ = _pause_at(tmp_path)
    g2 = _guard(tmp_path / "split.json", c)
    args = dict(generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0)
    held = kw.pop("held_cards", CARD)
    args.update(kw)
    with pytest.raises(G.B4FBudgetStop, match=match):
        g2.admit_segment(UNIT, held, 10.0, **args)
    assert g2.state["active"] is None


def test_carried_allowance_comes_from_the_guard_records_not_the_open_entry(tmp_path):
    c, _ = _pause_at(tmp_path)
    g2 = _guard(tmp_path / "split.json", c)
    g2.state["open_starts"][UNIT]["carried_card_s"] = 100.0                    # tampered summary
    with pytest.raises(G.B4FBudgetStop, match="inconsistent"):
        g2.admit_segment(UNIT, CARD, 10.0, generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0)


def test_unclean_pauses_are_refused_and_must_settle_stopped(tmp_path):
    for case in ("stopped", "deadline", "unconfirmed", "outcome", "none"):
        c = Clock()
        g = _guard(tmp_path / f"{case}.json", c)
        g.admit(UNIT, CARD, 0.0)
        _stop_deadman(g)
        kw = {"actual_card_seconds": 10.0}
        if case == "stopped":
            g.persist_stop_before_release(UNIT, "probe")
        elif case == "deadline":
            g.state["active"]["deadline_triggered"] = True
        elif case == "unconfirmed":
            g.state["active"]["release_unconfirmed"] = True
        elif case == "outcome":
            kw["outcome"] = {"score": 1.0}
        else:
            kw["actual_card_seconds"] = None
        with pytest.raises(G.B4FBudgetStop, match="clean confirmed release"):
            g.settle(UNIT, status="paused", **kw)
        assert g.state["active"] is not None                                   # refused: still active
        assert UNIT not in (g.state.get("open_starts") or {})                  # no segment was opened
        rec = g.settle(UNIT, actual_card_seconds=10.0, status="stopped")
        assert rec["status"] == "stopped" and rec["outcome"] is None


def test_segments_aggregate_once_into_one_terminal_disposition(tmp_path):
    c, seg1 = _pause_at(tmp_path, held=1200.0)
    g2 = _guard(tmp_path / "split.json", c)
    g2.admit_segment(UNIT, CARD, 10.0, generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0)
    _stop_deadman(g2)
    seg2 = g2.settle(UNIT, actual_card_seconds=300.0, status="paused")
    g3 = _guard(tmp_path / "split.json", c)
    g3.admit_segment(UNIT, CARD, 20.0, generation=3, checkpoint_sha256=CK, completion_need_card_s=60.0,
                     carried_check_card_s=1500.0)
    _stop_deadman(g3)
    term = g3.settle(UNIT, actual_card_seconds=500.0, status="complete", outcome={"fixture": 1})
    assert term["kind"] == "start_terminal" and term["generation"] == 3
    assert term["start_segments"] == [seg1["segment_sha256"], seg2["segment_sha256"]]
    assert term["start_charged_card_seconds"] == pytest.approx(2000.0)      # = uninterrupted 2,000 (Local B5)
    st = G.B4FBudgetGuard(tmp_path / "split.json").state
    assert st["spent_card_seconds"] == pytest.approx(2000.0)                  # every charge counted once
    assert [u["status"] for u in st["units"]] == ["paused", "paused", "complete"]
    assert UNIT not in st["open_starts"] and st["closed_starts"][UNIT]["status"] == "complete"
    g4 = _guard(tmp_path / "split.json", c)
    with pytest.raises(G.B4FBudgetStop, match="terminal settlement"):
        g4.admit(UNIT, CARD, 30.0)                                             # never a second terminal
    with pytest.raises(G.B4FBudgetStop, match="no paused segment"):
        g4.admit_segment(UNIT, CARD, 30.0, generation=4, checkpoint_sha256=CK, completion_need_card_s=1.0)


def test_stop_before_the_pause_is_terminal_and_never_resumed(tmp_path):
    c = Clock()
    g = _guard(tmp_path / "s.json", c)
    g.admit(UNIT, CARD, 0.0)
    _stop_deadman(g)
    assert _watch(g, 3600.0, 3600.0)["action"] != "continue"
    with pytest.raises(G.B4FBudgetStop):
        g.settle(UNIT, actual_card_seconds=3600.0, status="paused")
    g.settle(UNIT, actual_card_seconds=3600.0, status="stopped")
    assert g.state["first_stop_reason"]


def test_failed_recovery_records_the_first_cause_as_unit_stop(tmp_path):
    c, _ = _pause_at(tmp_path, held=100.0)
    g2 = _guard(tmp_path / "split.json", c)
    g2.admit_segment(UNIT, CARD, 10.0, generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0)
    _stop_deadman(g2)
    g3 = G.B4FBudgetGuard(tmp_path / "split.json")                             # the segment process died
    res = g3.recover_dead_unit(UNIT, cause="checkpoint_reconcile_failed")
    s = res["settlement"]
    assert s["status"] == "stopped" and s["outcome"] is None
    assert s["evidence"]["unit_stop"] == "budget_stop_checkpoint_reconcile_failed"
    assert s["kind"] == "start_terminal" and s["generation"] == 2               # one terminal for the start
    # unconfirmed release: the carried single liability, never a renewed 3,660
    assert s["charged_card_seconds"] == pytest.approx(G.CHARGE_BOUND_CARD_SECONDS - 100.0)


def test_unsegmented_units_are_unchanged(tmp_path):
    c = Clock()
    g = _guard(tmp_path / "u.json", c)
    g.admit(UNIT, CARD, 0.0)
    _stop_deadman(g)
    act = g.state["active"]
    assert "carried" not in act and "segment" not in act
    assert G.B4FBudgetGuard._deadline_card_seconds(act) == G.UNIT_DEADLINE_CARD_SECONDS
    rec = g.settle(UNIT, actual_card_seconds=10.0, status="complete")
    assert "kind" not in rec and "generation" not in rec
