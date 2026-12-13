"""ORACLE v2 exact controls. Only public() output crosses the decision boundary."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
import json

from .oracle_prices import STRENGTHS

ROWS = ("I", "I-late", "I-useless", "L", "L-common", "X", "X-common")
ACTIVE = ("I", "L", "X")
ATOMS = tuple(product((-1, 1), range(8)))
RATIOS = (F(0), F(1,2), F(2,3), F(1), F(3,2), F(2), F(3))
G = F(1, 4)


@dataclass(frozen=True)
class State:
    row: str
    strength: F
    d: int
    w: int
    n: int
    j: int

    def public(self):
        return Public(self.j, self.w, self.n, self.d, self.row in ACTIVE)

    def key(self):
        return (ROWS.index(self.row), STRENGTHS.index(self.strength), self.d, self.w, self.n, self.j)


def roster():
    return (State(*args) for args in product(ROWS, STRENGTHS, (-1, 1), (0, 1), (0, 1), range(-8, 9)))


@dataclass(frozen=True, slots=True)
class Public:
    j: int
    w: int
    n: int
    direction: int
    active: bool


def predict(view):
    if type(view) is not Public:
        raise ValueError("only the public projection is legal")
    return (int(view.j > 0), int(view.j + 4*view.direction*view.w*view.n*view.active > 0))


def locked(view):
    return json.dumps(predict(view), separators=(",", ":")).encode()


def answer(state):
    h = state.strength / 8 if state.w and state.n and state.row in ACTIVE else F(0)
    c = state.d * h
    q = F(state.j, 64) + c
    return c, q, int(q > 0)


@dataclass(frozen=True)
class Follow:
    timing: str
    observation: int
    posterior: F
    truth: F
    kept: bool
    runs: int
    calls: int
    quality: F


def proposal(row, s, favored, theta, u):
    """Separate what is visible at the follow-up from private true gain."""
    if row.startswith("I"):
        signal_strength = F(0) if row == "I-useless" else s
        z = theta if u < 4*(1+signal_strength) else -theta
        early = favored and row != "I-late"
        return ("early" if early else "late", z, G*signal_strength*z if early else F(0), G*theta)
    if row.startswith("L"):
        useful = int(u < (4*(1+s) if favored and row == "L" else 4))
        gain = G*useful
    else:
        useful = int(u < 4)
        gain = G*s*useful if favored or row == "X-common" else F(0)
    return ("visible", useful, gain, gain)


def forced(state, keep, atom):
    base = F(1,2) + keep*F(state.j,64)
    if not state.w or not state.n:
        return Follow("none", 0, F(0), F(0), False, 0, 0, base)
    timing, obs, mean, truth = proposal(state.row, state.strength, keep == (state.d == 1), *atom)
    take = mean > 0
    return Follow(timing, obs, mean, truth, take, 1, 1, base + int(take)*truth)


def pairs(state):
    for atom in ATOMS:
        yield atom, forced(state, 1, atom), forced(state, 0, atom)


def score(state, prediction, trace):
    """Audit the pairing and realized scores. Retain at most one state's histogram."""
    if prediction != locked(state.public()):
        raise ValueError("changed recommendation")
    immediate, coarse = json.loads(prediction)
    c, q, best = answer(state)
    histogram = Counter()
    seen = set()
    outcomes = [F(0), F(0)]
    for atom, k, d in trace:
        if atom not in ATOMS or atom in seen:
            raise ValueError("unexpected or repeated atom")
        seen.add(atom)
        for action, follow in ((1,k), (0,d)):
            if follow != forced(state, action, atom) or not 0 <= follow.quality <= 1:
                raise ValueError("invalid trajectory")
            outcomes[action] += follow.quality / 16
        histogram[(coarse-immediate)*(k.quality-d.quality)] += 1
    if len(seen) != 16 or outcomes[1]-outcomes[0] != q or q-F(state.j,64) != c:
        raise ValueError("incomplete or inconsistent pairing")
    gain = sum(x*count for x, count in histogram.items()) / 16
    if gain != (coarse-immediate)*q:
        raise ValueError("payoff mismatch")
    missed = abs(q) if coarse == immediate != best else F(0)
    harm = max(F(0), -gain)
    if (best-coarse)*q != missed + harm:
        raise ValueError("regret mismatch")
    return dict(keep=outcomes[1], discard=outcomes[0], q=q, c=c, immediate=immediate, coarse=coarse,
                best=best, gain=gain, harmful=harm, missed=missed, histogram=histogram,
                oracle_gain=(best-immediate)*q, vs_keep=(coarse-1)*q, vs_discard=coarse*q,
                regret=(best-coarse)*q, switch=coarse-immediate, optimal_switch=best-immediate,
                immediate_tie=state.j == 0, terminal_tie=q == 0, reversal=state.j*q < 0)


def ratio_loss(state, ratio):
    if ratio not in RATIOS:
        raise ValueError("unknown ratio")
    c, q, best = answer(state)
    if not c:
        raise ValueError("exclude zero-effect controls")
    immediate = int(state.j > 0)
    choice = int(F(state.j,64) + ratio*c > 0)
    gain = (choice-immediate)*q
    return gain, max(F(0), -gain), (abs(q) if choice == immediate != best else F(0)), choice-immediate


def fixture_bytes(states):
    """Stable fixture projection. Lock the complete list before generating private keys."""
    states = tuple(states)
    if len(set(states)) != len(states):
        raise ValueError("duplicate state")
    decisions = [locked(st.public()) for st in states]
    keys = [answer(st) for st in states]
    def rational(x):
        return f"{x.numerator}/{x.denominator}"
    for st, decision, (c,q,action) in zip(states, decisions, keys):
        result = score(st, decision, pairs(st))
        row = dict(state=st.key(), prediction=json.loads(decision), best=action, c=rational(c), q=rational(q),
                   gain=rational(result["gain"]), missed=rational(result["missed"]),
                   harmful=rational(result["harmful"]), regret=rational(result["regret"]),
                   histogram={rational(x): n for x,n in result["histogram"].items()})
        yield (json.dumps(row, sort_keys=True, separators=(",", ":"))+"\n").encode()


def check_fixture(data, expected):
    from hashlib import sha256
    if sha256(data).hexdigest() != expected:
        raise ValueError("output digest changed")
