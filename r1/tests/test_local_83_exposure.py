"""Local -83 batch 3 item 4: exposure and order tables (Science criteria item 4). Deterministic MODEL; CPU only.

The tables show where a prebound, outcome-independent trigger would place pauses. They are not evidence of
equivalence; they show that exposure is not neutral even when the trigger is: it depends on position, on
slowdowns and on history length, so pauses must be counterbalanced and reported by task, arm and position."""
from __future__ import annotations

import pytest

from r1.c3 import b4f_checkpoint as CK
from r1.tests import local_83_exposure as EX
from r1.tests import test_local_83_checkpoint as TC

EQUAL = {"K": 10.0, "P": 10.0, "L": 10.0, "X": 10.0}
SLOW_K = {"K": 15.0, "P": 10.0, "L": 10.0, "X": 10.0}
SLOW_P = {"K": 10.0, "P": 15.0, "L": 10.0, "X": 10.0}


@pytest.fixture(scope="module")
def roster():
    return EX.roster(14)


def _rate(table, key):
    return table[key]["pauses"] / table[key]["opportunities"]


def test_trigger_is_prospective_and_reads_resource_fields_only():
    t = CK.ProspectiveTrigger(held_card_seconds_ceiling=300.0)
    assert t.should_pause({"next_index": 3, "held_card_seconds": 300.0})
    with pytest.raises(CK.CheckpointStop):
        t.should_pause({"next_index": 3, "held_card_seconds": 1.0, "current_best": 0.9})


def test_tables_equal_speeds_roster_and_reversed_orders(roster):
    fwd = EX.exposure(roster, base=EQUAL)
    rev = EX.exposure(roster, base=EQUAL, reverse_orders=True)
    flat = EX.exposure(roster, base=EQUAL, growth=0.0)
    TC._record("b3_exposure_equal", {"forward": fwd, "reversed": rev, "no_history_growth": flat})
    # roster facts the tables rest on: X is last in every start, so X exposure IS last-position exposure
    assert fwd["starts"] == 14 and fwd["x_position_counts"] == {3: 14}
    # a neutral trigger is not neutral by position: the first arm of a start is never paused (the clock
    # starts at admission), the last position is paused most per opportunity, and the pause cap removes
    # opportunities from later positions (X: fewer opportunities)
    pos = fwd["by_position"]
    assert pos["0"]["pauses"] == 0 and _rate(pos, "3") > _rate(pos, "1")
    assert pos["3"]["opportunities"] < pos["0"]["opportunities"]
    # K/P precedence: the arm run second is the one paused; the balanced roster (7 of 14 K-first) makes the
    # K and P totals equal at equal speeds. A roster that is not balanced would not.
    kp = fwd["by_kp_precedence"]
    assert _rate(kp, "K|P_first") > _rate(kp, "K|K_first") and _rate(kp, "P|K_first") > _rate(kp, "P|P_first")
    assert fwd["k_first_starts"] * 2 == fwd["starts"]
    assert fwd["by_arm"]["K"] == fwd["by_arm"]["P"]
    # reversing every order moves exposure with position, not with arm identity
    assert rev["by_arm"] != fwd["by_arm"] and rev["x_position_counts"] == {0: 14}
    assert _rate(rev["by_arm"], "X") < _rate(fwd["by_arm"], "X")
    # history growth changes where pauses fall (the quartile table), not their total here
    assert fwd["by_index_quartile"] != flat["by_index_quartile"]


def test_asymmetric_slowdown_and_its_reversal(roster):
    sk = EX.exposure(roster, base=SLOW_K)
    sp = EX.exposure(roster, base=SLOW_P)
    eq = EX.exposure(roster, base=EQUAL)
    TC._record("b3_exposure_slowdown", {"slow_K": sk, "slow_P": sp, "equal": eq})
    # the slowed arm accumulates held time faster and is paused more often per opportunity than the other
    assert _rate(sk["by_arm"], "K") > _rate(sk["by_arm"], "P")
    assert _rate(sp["by_arm"], "P") > _rate(sp["by_arm"], "K")
    # reversal: the K-P exposure gap changes sign when the slowdown is reversed
    gap_k = _rate(sk["by_arm"], "K") - _rate(sk["by_arm"], "P")
    gap_p = _rate(sp["by_arm"], "K") - _rate(sp["by_arm"], "P")
    assert gap_k > 0 > gap_p


def test_kp_precedence_and_x_position_are_reported(roster):
    eq = EX.exposure(roster, base=EQUAL)
    kp = eq["by_kp_precedence"]
    assert set(kp) == {"K|K_first", "K|P_first", "P|K_first", "P|P_first"}
    assert 0 < eq["k_first_starts"] < eq["starts"]
    TC._record("b3_exposure_kp_x", {"by_kp_precedence": kp, "x_position_counts": eq["x_position_counts"],
                                    "k_first_starts": eq["k_first_starts"]})
