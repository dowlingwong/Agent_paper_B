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


# ------------------------------------------------------------------ step 2: runner side (Q5 paused, Q7 refusal)
def _runner(tmp_path, version):
    from r1.c3 import b4f_roster as RO
    from r1.c3 import b4f_runner as BR
    roster = RO.build_roster(n=14)
    cid = sorted(roster["starts"], key=lambda r: r["order"])[0]["campaign_id"]
    tmp_path.mkdir(parents=True, exist_ok=True)
    clock = Clock(100.0)
    r = BR.B4FUnitRunner(unit_id=cid, attempt_id=cid + "__a01", host="h", card="GPU-x",
                         attempt_root=tmp_path / "a", budget_state_path=tmp_path / "b.json",
                         storage_state_path=tmp_path / "s.json",
                         release_primary=lambda u, why: {"released": True},
                         release_fallback=lambda u, why: {"released": True}, clock=clock,
                         accounting_version=version)
    r.admit(host_free_bytes={"h": 20 << 30}, host_free_entries={"h": 2_000_000}, now=100.0)
    _stop_deadman(r.budget)
    return r, clock


def test_runner_pause_writes_an_immutable_segment_and_no_terminal(tmp_path):
    from r1.c3 import b4f_runner as BR
    r, clock = _runner(tmp_path, BR.ACCOUNTING_V2_T1)
    clock.t = 160.0
    rec = r.settle(status="paused", actual_card_seconds=55.0)
    assert rec["status"] == "paused" and rec["kind"] == "segment"
    assert rec["charged_card_seconds"] == pytest.approx(60.0)        # through the confirmed release (T1)
    assert rec["evidence"]["accounting_version"] == BR.ACCOUNTING_V2_T1
    assert not (tmp_path / "a" / "terminal.json").exists()
    seg = tmp_path / "a" / "segments" / "paused-001.json"
    assert seg.is_file()
    st = G.B4FBudgetGuard(tmp_path / "b.json").state
    assert st["stopped"] is False and st["open_starts"][r.unit_id]["carried_card_s"] == pytest.approx(60.0)


def test_runner_pause_needs_v2_t1_and_no_stop(tmp_path):
    from r1.c3 import b4f_runner as BR
    r, _ = _runner(tmp_path / "v1", BR.ACCOUNTING_V1)
    with pytest.raises(BR.B4FRunnerError, match="v2-t1 only"):
        r.settle(status="paused", actual_card_seconds=1.0)
    r2, _ = _runner(tmp_path / "st", BR.ACCOUNTING_V2_T1)
    r2.budget.persist_stop_before_release(r2.unit_id, "probe")
    with pytest.raises(BR.B4FRunnerError, match="cannot pause"):
        r2.settle(status="paused", actual_card_seconds=1.0)


@pytest.mark.parametrize("key", ["checkpoint_refusal", "recovery_cause"])
def test_runner_refusal_is_never_settled_interrupted(tmp_path, key):
    from r1.c3 import b4f_runner as BR
    r, _ = _runner(tmp_path, BR.ACCOUNTING_V2_T1)
    with pytest.raises(BR.B4FRunnerError, match="never interrupted"):
        r.settle(status="interrupted", actual_card_seconds=1.0, evidence={key: "reconcile_failed"})
    rec = r.settle(status="stopped", actual_card_seconds=1.0,
                   evidence={key: "reconcile_failed", "unit_stop": "reconcile_failed"})
    assert rec["status"] == "stopped" and rec["outcome"] is None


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


# ------------------------------------------------------------------ step 3: Q3 same-attempt re-entry (runner)
FREE = dict(host_free_bytes={"h": 20 << 30}, host_free_entries={"h": 2_000_000})


def _mk(tmp_path, clock, *, attempt_suffix="__a01", card="GPU-x", version=None, root="a", link=None):
    from r1.c3 import b4f_roster as RO
    from r1.c3 import b4f_runner as BR
    roster = RO.build_roster(n=14)
    cid = sorted(roster["starts"], key=lambda r: r["order"])[0]["campaign_id"]
    return BR.B4FUnitRunner(unit_id=cid, attempt_id=cid + attempt_suffix, host="h", card=card,
                            attempt_root=tmp_path / root, budget_state_path=tmp_path / "b.json",
                            storage_state_path=tmp_path / "s.json",
                            release_primary=lambda u, why: {"released": True},
                            release_fallback=lambda u, why: {"released": True}, clock=clock,
                            accounting_version=version or BR.ACCOUNTING_V2_T1, controller_link=link)


def _paused(tmp_path, through=60.0):
    from r1.c3 import b4f_runner as BR
    r, clock = _runner(tmp_path, BR.ACCOUNTING_V2_T1)
    clock.t = 100.0 + through
    seg = r.settle(status="paused", actual_card_seconds=1.0)
    return r, clock, seg


def test_resume_reenters_the_same_attempt_with_the_carried_allowance(tmp_path):
    r, clock, seg = _paused(tmp_path)
    clock.t = 500.0
    r2 = _mk(tmp_path, clock)                                                  # a fresh process
    rec = r2.admit_segment(generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0,
                           carried_check_card_s=60.0, **FREE)
    _stop_deadman(r2.budget)
    assert rec["attempt_id"] == r.attempt_id and rec["generation"] == 2 and rec["card"] == "GPU-x"
    assert rec["deadline_card_seconds"] == pytest.approx(3540.0)               # 3,600 - 60 carried
    assert rec["charge_bound_card_seconds"] == pytest.approx(3600.0)           # one 60 s liability, not renewed
    assert (tmp_path / "a" / "segments" / "002" / "admission.json").is_file()
    own = [e for e in r2.budget.state["ledger_entries"] if e["attempt_id"] == r.attempt_id]
    assert own and own[0]["segment_sha256"] == [seg["segment_sha256"]] and own[0]["exposed"] is True
    clock.t = 530.0
    seg2 = r2.settle(status="paused", actual_card_seconds=1.0)
    assert seg2["generation"] == 2 and (tmp_path / "a" / "segments" / "paused-002.json").is_file()


def test_resume_refuses_another_card_or_runtime_and_leaves_the_start_open(tmp_path):
    from r1.c3 import b4f_runner as BR
    _, clock, _ = _paused(tmp_path)
    with pytest.raises(BR.B4FRunnerError, match="card differs"):
        _mk(tmp_path, clock, card="GPU-y").admit_segment(
            generation=2, checkpoint_sha256=CK, completion_need_card_s=1.0, **FREE)
    with pytest.raises(BR.B4FRunnerError, match="runtime recorded at its pause"):
        _mk(tmp_path, clock, version=BR.ACCOUNTING_V1).admit_segment(
            generation=2, checkpoint_sha256=CK, completion_need_card_s=1.0, **FREE)
    with pytest.raises(BR.B4FRunnerError, match="attempt_id differs"):        # a new attempt never resumes
        _mk(tmp_path, clock, attempt_suffix="__a02").admit_segment(
            generation=2, checkpoint_sha256=CK, completion_need_card_s=1.0, **FREE)
    st = G.B4FBudgetGuard(tmp_path / "b.json").state
    assert st["stopped"] is False and st["active"] is None and _mk(tmp_path, clock).unit_id in st["open_starts"]
    assert not (tmp_path / "a" / "terminal.json").exists() and not (tmp_path / "a" / "segments" / "002").exists()


def test_a_claimed_generation_is_a_duplicate_and_in_flight(tmp_path):
    _, clock, _ = _paused(tmp_path)
    (tmp_path / "a" / "segments" / "002").mkdir()                              # a racing claimant won
    with pytest.raises(G.B4FBudgetStop, match="ledger_unreconciled_or_ambiguous"):
        _mk(tmp_path, clock).admit_segment(generation=2, checkpoint_sha256=CK, completion_need_card_s=1.0, **FREE)
    fresh = G.B4FBudgetGuard(tmp_path / "x.json")
    res = fresh.reconcile_attempt_directories([tmp_path])
    assert res["reconciled"] is False and "in flight" in res["reason"]
    assert not (tmp_path / "a" / "terminal.json").exists()


def test_a_new_attempt_of_a_paused_start_is_refused(tmp_path):
    _, clock, _ = _paused(tmp_path)
    r3 = _mk(tmp_path, clock, attempt_suffix="__a02", root="a2")
    with pytest.raises(G.B4FBudgetStop):
        r3.admit(now=600.0, **FREE)
    assert not (tmp_path / "a2").exists()


def test_a_paused_directory_no_longer_blocks_reconciliation(tmp_path):
    # the step-2 gap: a paused start's directory (no terminal.json) refused every reconciliation
    _paused(tmp_path, through=60.0)
    res = G.B4FBudgetGuard(tmp_path / "x.json").reconcile_attempt_directories([tmp_path])
    assert res["reconciled"] is True
    assert res["reconciled_actual_gpu_h"] * 3600.0 == pytest.approx(60.0)


def test_tampered_segment_record_refuses_reconciliation(tmp_path):
    import json
    _paused(tmp_path)
    p = tmp_path / "a" / "segments" / "paused-001.json"
    rec = json.loads(p.read_text())
    rec["charged_card_seconds"] = 1.0
    p.write_text(json.dumps(rec))
    res = G.B4FBudgetGuard(tmp_path / "x.json").reconcile_attempt_directories([tmp_path])
    assert res["reconciled"] is False and "digest mismatch" in res["reason"]


def test_failed_reentry_settles_the_start_stopped_once(tmp_path):
    import json
    _, clock, seg = _paused(tmp_path, through=3590.0)
    clock.t = 4000.0
    r2 = _mk(tmp_path, clock)
    with pytest.raises(G.B4FBudgetStop, match="insufficient remaining allowance"):
        r2.admit_segment(generation=2, checkpoint_sha256=CK, completion_need_card_s=60.0, **FREE)
    term = json.loads((tmp_path / "a" / "terminal.json").read_text())
    assert term["status"] == "stopped" and term["kind"] == "start_terminal" and term["outcome"] is None
    assert term["evidence"]["unit_stop"] == "budget_stop_segment_reentry_refused"
    assert term["evidence"]["failed_recovery"] is True and term["start_segments"] == [seg["segment_sha256"]]
    assert (tmp_path / "a" / "segments" / "002" / "refusal.json").is_file()
    st = G.B4FBudgetGuard(tmp_path / "b.json").state
    assert st["stopped"] and r2.unit_id not in st["open_starts"]
    assert st["spent_card_seconds"] == pytest.approx(3590.0)                   # no further charge
    res = G.B4FBudgetGuard(tmp_path / "x.json").reconcile_attempt_directories([tmp_path])
    assert res["reconciled"] and res["reconciled_actual_gpu_h"] * 3600.0 == pytest.approx(3590.0)


def test_segmented_terminal_counts_the_whole_start_in_the_ledger(tmp_path):
    _, clock, _ = _paused(tmp_path, through=60.0)
    clock.t = 500.0
    r2 = _mk(tmp_path, clock)
    r2.admit_segment(generation=2, checkpoint_sha256=CK, completion_need_card_s=10.0, **FREE)
    _stop_deadman(r2.budget)
    clock.t = 530.0
    term = r2.settle(status="complete", actual_card_seconds=1.0, outcome={"fixture": 1})
    assert term["kind"] == "start_terminal" and term["start_charged_card_seconds"] == pytest.approx(90.0)
    res = G.B4FBudgetGuard(tmp_path / "x.json").reconcile_attempt_directories([tmp_path])
    # before step 3 a fresh ledger counted only the last segment (30 card-s)
    assert res["reconciled"] and res["reconciled_actual_gpu_h"] * 3600.0 == pytest.approx(90.0)


def test_unit_journal_refuses_duplicate_or_out_of_order_resumes(tmp_path):
    from r1.c3 import b4f_controller as BC
    link = BC.UnitLink(tmp_path / "start", unit_id="u", attempt_id="u__a01")
    with pytest.raises(BC.ControllerError, match="does not follow"):
        link.segment_resumed(2, CK)                                            # nothing paused yet
    link.segment_paused(1, "s1")
    link.segment_resumed(2, CK)
    with pytest.raises(BC.ControllerError, match="duplicate resume"):
        link.segment_resumed(2, CK)
    with pytest.raises(BC.ControllerError, match="does not follow"):
        link.segment_resumed(3, CK)                                            # generation 2 never paused
    link.unit_stop("held_card_seconds_deadline")
    with pytest.raises(BC.ControllerError, match="never pauses"):
        link.segment_paused(2, "s2")
    with pytest.raises(BC.ControllerError):
        link.segment_resumed(3, CK)
