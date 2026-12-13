"""Frozen ORACLE.md v2 controls only. No predictive study or full-panel run."""
from dataclasses import replace
from fractions import Fraction as F
from hashlib import sha256
from itertools import product

import pytest

from paperc.esyn import oracle_exact as E, oracle_prices as P


@pytest.mark.parametrize("price,objective,action,runs", [
    (F(1,16), F(1,4), "keep", 2), (F(1,8), F(1,8), "skip", 1)])
def test_fixed_price(price, objective, action, runs):
    assert list(P.fixed_price(price)) == [
        (i, ("keep", "pass", action, "skip"), objective, runs, 3, 4-runs, 0) for i in range(32)]


def test_decision_tree_all_residuals():
    for w,n in product(range(4),range(5)):
        value, actions = P.decision_tree(w,n)
        assert P.value(w,n) == value
        if w and n:
            assert tuple(P.move(w,n,v) for v in P.OFFERS) == actions
            for execute, keep, left, calls in actions:
                assert calls == n-1 and left == w-execute and (not keep or execute)
        else:
            assert not actions and not value
            with pytest.raises(ValueError):
                P.price(w,n)
    assert P.price(1,2) == F(1,12)
    assert [P.price(*b) for b in P.BUDGETS] == [0,0,F(7,144),F(11,144)]
    assert P.move(1,2,F(1,16)) == (False,False,1,1)


def tape_score(row, strength, favored, w, n, atom, tape):
    # The priced special decision sees the signal before execution. The
    # unpriced ORACLE panel always executes, even for an identity with zero gain.
    _, _, posterior, truth = E.proposal(row, strength, favored, *atom)
    skip = P.decision_tree(w,n-1)[0]
    run = P.decision_tree(w-1,n-1)[0] + max(F(0), posterior)
    execute = run > skip
    score = truth if execute and posterior > 0 else F(0)
    w -= execute
    for v in tape:
        n -= 1
        if not w:
            break
        _, actions = P.decision_tree(w,n)
        _, keep, w, _ = actions[P.OFFERS.index(v)]
        if keep:
            score += v
    return score


def test_48_priced_cases_by_paired_tapes():
    grid = list(P.formula_grid())
    assert len({r[:4] for r in grid}) == len(grid) == 48
    for w,n,s,row,h in grid:
        total = F(0)
        for atom, tape in product(E.ATOMS, product(P.OFFERS, repeat=n-1)):
            a,b = (tape_score(row,s,side,w,n,atom,tape) for side in (True,False))
            total += a-b
        assert h == total / (16*3**(n-1))


EXPECTED = {
    (F(1,4),-1): (1,1,2,0,F(-1,32)), (F(1,4),1): (2,1,1,0,F(1,32)),
    (F(3,4),-1): (4,0,0,1,F(7,32)), (F(3,4),1): (4,0,0,2,F(9,32)),
}


@pytest.mark.parametrize("channel", E.ACTIVE)
def test_frozen_answers(channel):
    margins = []
    for (s,d), expected in EXPECTED.items():
        states = [E.State(channel,s,d,1,1,j) for j in range(-8,9)]
        locks = [E.locked(state.public()) for state in states]
        keys = [E.answer(state) for state in states]
        results = [E.score(st,lock,E.pairs(st)) for st,lock in zip(states,locks)]
        assert [(r["c"],r["q"],r["best"]) for r in results] == keys
        tally = (sum(r["gain"] > 0 for r in results),
                 sum(r["gain"] == 0 and bool(r["switch"]) for r in results),
                 sum(r["harmful"] > 0 for r in results),
                 sum(r["missed"] > 0 for r in results), sum(r["gain"] for r in results))
        assert tally == expected
        for st,r in zip(states,results):
            assert sum(r["histogram"].values()) == 16
            assert r["best"] == int(r["keep"] > r["discard"])
            assert r["optimal_switch"] == (int(-r["c"]*64 < st.j <= 0) if d == 1
                                           else -int(0 < st.j <= -r["c"]*64))
            for ratio in E.RATIOS:
                gain, harm, missed, switch = E.ratio_loss(st,ratio)
                assert r["oracle_gain"] - gain == harm + missed
                if ratio == 1:
                    assert harm == missed == 0
                if not ratio:
                    assert switch == 0
        margins.extend(results)
    assert sum(r["gain"] for r in margins[:34]) == 0
    assert sum(r["gain"] for r in margins[34:])/34 == F(1,68)
    assert sum(r["gain"] for r in margins)/68 == F(1,136)
    assert sum(not r["switch"] for r in margins) == 52
    assert sum(r["harmful"] > 0 for r in margins) == sum(r["missed"] > 0 for r in margins) == 3


def test_roster_projection_and_controls():
    keys = [st.key() for st in E.roster()]
    assert keys == sorted(set(keys)) and len(keys)*16 == 60928
    locks = set()
    for channel,s in product(E.ACTIVE,P.STRENGTHS):
        st = E.State(channel,s,1,1,1,0)
        locks.add(E.locked(st.public()))
        with pytest.raises(ValueError):
            E.predict(st)
    assert len(locks) == 1
    for row,(w,n) in product(E.ROWS,product(range(2),repeat=2)):
        if w*n and row in E.ACTIVE:
            continue
        st = E.State(row,F(1,2),1,w,n,0)
        trace = list(E.pairs(st))
        result = E.score(st,E.locked(st.public()),trace)
        assert result["q"] == result["c"] == result["best"] == result["switch"] == 0
        assert all(f.calls == f.runs == w*n for _,k,d in trace for f in (k,d))
        if row in ("I-late","I-useless"):
            assert not any(f.kept for _,k,d in trace for f in (k,d))
        with pytest.raises(ValueError):
            E.ratio_loss(st,F(1))


def test_immutable_pairing_hidden_truth_and_late_signal():
    st = E.State("I",F(1,2),1,1,1,0)
    locked = E.locked(st.public())
    trace = list(E.pairs(st))
    atom,k,d = trace[-1]
    assert d.timing == "late" and not d.kept
    assert any(x < 0 for x in E.score(st,locked,trace)["histogram"])
    for bad in (trace[:-1], trace+[trace[0]], trace[:-1]+[(atom,d,k)],
                trace[:-1]+[(atom,k,replace(d,kept=True))], trace[:-1]+[(atom,replace(k,runs=0),d)]):
        with pytest.raises(ValueError):
            E.score(st,locked,bad)
    with pytest.raises(ValueError):
        E.score(st,b"[1,1]",trace)
    for row in ("L","X"):
        st = replace(st,row=row)
        for (_,u),k,d in E.pairs(st):
            if row == "L":
                assert k.truth == F(int(u<6),4) and d.truth == F(int(u<4),4)
            else:
                assert k.observation == d.observation == int(u<4)
                assert d.truth == 0 and k.truth == F(int(u<4),8)


def test_fixture_replay_and_output_pin():
    panel = [s for s in E.roster() if s.row in E.ACTIVE and s.w*s.n and s.strength in (F(1,4),F(3,4))]
    assert len(panel) == 204
    data = b"".join(E.fixture_bytes(panel))
    pin = "4719a1a38cd37f9c7b3c685288f5b609d8ccda559a3e12f0a0a92b8e137d2e8a"
    assert sha256(data).hexdigest() == pin
    E.check_fixture(b"".join(E.fixture_bytes(panel)), pin)
    with pytest.raises(ValueError):
        E.check_fixture(data+b" ", pin)
    with pytest.raises(ValueError):
        list(E.fixture_bytes(panel+panel[:1]))
