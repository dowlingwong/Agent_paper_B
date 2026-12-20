"""A100 Stage 0 G5 (compute/20261219-75 add. 137): ladder -> HTCondor limits, INACTIVE design module. CPU only."""
from __future__ import annotations

import pytest

from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_htcondor_limits as H
from r1.c3 import b4f_ladder as L

R4_TRANSFER_IN_S = 274.0          # measured on TOpAS, 19 Dec r4 (760398.0)


def _limits(T: float, R: float, **kw):
    args = dict(transfer_in_bound_s=R4_TRANSFER_IN_S, transfer_out_bound_s=10.0, in_job_stop_s=6.0,
                vacate_bound_s=60.0, queue_age_s=2700.0)
    args.update(kw)
    return H.htcondor_limits(L.make_ladder(0.0, T, R), **args)


def test_tight_ada_span_has_no_room_for_htcondor_transfer_or_the_hold_interval():
    # the 8h r3 plan (R - T = LEAD + TAIL = 25 s) fits the Ada lane, not HTCondor: both outer layers conflict
    lim = _limits(30579.0, 30604.0)
    assert len(lim["violations"]) == 2
    assert any("input transfer" in v for v in lim["violations"])
    assert any("pre-empt the in-job dead-man" in v for v in lim["violations"])
    with pytest.raises(L.LadderError):
        H.periodic_hold_expression(lim)


def test_minimum_span_slack_on_htcondor_is_lead_plus_max_of_interval_and_tail_plus_transfer():
    T = 30579.0
    need = CT.LEAD_S + max(H.DEFAULT_PERIODIC_EXPR_INTERVAL_S, CT.TAIL_S + R4_TRANSFER_IN_S)   # 299 s
    assert need == 299.0
    assert _limits(T, T + need)["violations"] == []
    assert _limits(T, T + need - 1.0)["violations"] != []


@pytest.mark.parametrize("x_in", [0.0, 10.0, 38.0, 39.0, 60.0, 274.0, 600.0])
def test_minimum_slack_is_lead_plus_tail_plus_max_of_interval_and_transfer(x_in):
    # add. 140 F1: layer 3 is checked against F + TAIL_S, so a small transfer no longer lets the minimum span put
    # the hold inside the in-job tail. Exact at integer T and R: need passes, need - 1 fails.
    T = 30579.0
    need = CT.LEAD_S + CT.TAIL_S + max(H.DEFAULT_PERIODIC_EXPR_INTERVAL_S, x_in)
    ok = _limits(T, T + need, transfer_in_bound_s=x_in)
    assert ok["violations"] == []
    assert ok["layer3_periodic_hold_after_claim_s"] >= ok["layer1_in_job"]["kill_at_claim_s"] + CT.TAIL_S
    assert _limits(T, T + need - 1.0, transfer_in_bound_s=x_in)["violations"] != []


def test_zero_transfer_old_minimum_span_now_flags_the_hold_inside_the_tail():
    # Local -80 add. 47 probe P6: X_in = 0, R - T = LEAD + iv = 64 s put the hold at F - t_acq, inside (F, F + TAIL]
    T = 30579.0
    lim = _limits(T, T + CT.LEAD_S + H.DEFAULT_PERIODIC_EXPR_INTERVAL_S, transfer_in_bound_s=0.0)
    assert lim["layer3_periodic_hold_after_claim_s"] == lim["layer1_in_job"]["kill_at_claim_s"]
    assert len(lim["violations"]) == 1 and "or its tail" in lim["violations"][0]
    assert _limits(T, T + 85.0, transfer_in_bound_s=0.0)["violations"] == []


def test_layers_fire_in_order_and_within_the_span():
    T, R = 30579.0, 30579.0 + 400.0
    lad = L.make_ladder(0.0, T, R)
    lim = _limits(T, R)
    assert lim["violations"] == []
    kill_claim = lim["layer1_in_job"]["kill_at_claim_s"]            # F - t_acq
    allowed = lim["layer2_allowed_job_duration_s"]                  # from execution start
    hold = lim["layer3_periodic_hold_after_claim_s"]               # from claim
    # layer 2 can never fire before layer 1, even with zero input transfer
    assert allowed >= kill_claim + CT.TAIL_S
    # with the declared transfer bound it still ends inside the span
    assert allowed + R4_TRANSFER_IN_S <= lad.hard_end - lad.t_acq
    # layer 3 is raised after F and, with one evaluation interval of lateness, by hard_end
    assert kill_claim + CT.TAIL_S <= hold and hold + H.DEFAULT_PERIODIC_EXPR_INTERVAL_S <= lad.hard_end - lad.t_acq
    assert lim["layer1_in_job"]["held_card_ceiling_s"] == pytest.approx(lad.held_card_ceiling_s)
    assert lim["worst_case_liability_card_s"] == pytest.approx(lad.hard_end - lad.t_acq + 60.0 + 60.0)
    expr = H.periodic_hold_expression(lim)
    assert "NumJobStarts > 1" in expr and f"> {hold}" in expr and "QDate > 2700" in expr


def test_release_bound_covers_in_job_stop_and_output_transfer():
    lim = _limits(30579.0, 30979.0, transfer_out_bound_s=58.0, in_job_stop_s=6.0)
    assert any("release bound" in v for v in lim["violations"])


@pytest.mark.parametrize("bad", [float("nan"), -1.0, True])
def test_inputs_are_checked(bad):
    with pytest.raises(L.LadderError):
        _limits(30579.0, 30979.0, vacate_bound_s=bad)
