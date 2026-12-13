"""Exact finite decision problems for ORACLE v2. No sampled or fitted inputs."""
from fractions import Fraction as F
from functools import cache
from itertools import product

OFFERS = (F(-1, 16), F(1, 16), F(3, 16))
BUDGETS = ((1, 1), (2, 2), (2, 3), (2, 4))
STRENGTHS = tuple(F(i, 4) for i in range(1, 5))


def _budget(w, n):
    if type(w) is not int or type(n) is not int or min(w, n) < 0:
        raise ValueError("invalid budgets")


@cache
def value(w, n):
    _budget(w, n)
    if not w or not n:
        return F(0)
    return sum(max(value(w, n-1), max(F(0), v) + value(w-1, n-1)) for v in OFFERS) / 3


def price(w, n):
    _budget(w, n)
    if not w or not n:
        raise ValueError("no decision at an exhausted state")
    return value(w, n-1) - value(w-1, n-1)


def move(w, n, v):
    if v not in OFFERS:
        raise ValueError("unknown offer")
    execute = max(0, v) > price(w, n)
    return (execute, execute and v > 0, w-int(execute), n-1)


@cache
def decision_tree(w, n):
    """Independently maximize at each visible node before revealing another offer."""
    _budget(w, n)
    if not w or not n:
        return F(0), ()
    branches = []
    total = F(0)
    for offer in OFFERS:
        options = []
        for execute, keep in ((False, False), (True, False), (True, True)):
            left = (w-int(execute), n-1)
            reward = decision_tree(*left)[0] + (offer if keep else 0)
            options.append((reward, (execute, keep, *left)))
        best, action = max(options, key=lambda x: x[0])
        total += best
        branches.append(action)
    return total / 3, tuple(branches)


def fixed_price(cost):
    """Compare the myopic rule against all legal paths via backward induction."""
    if cost not in (F(1, 16), F(1, 8)):
        raise ValueError("unknown control")
    # C mandatory, optional uninformative verification, D, E.
    rewards = (F(1,4), F(0), F(1,8), F(0))

    def solve(i, runs):
        if i == 4:
            return F(0), ()
        choices = []
        for action in (("discard", "keep") if i == 0 else
                       ("pass", "verify") if i == 1 else ("skip", "discard", "keep")):
            charge = int(action not in ("skip", "pass"))
            if charge <= runs:
                future, rest = solve(i+1, runs-charge)
                choices.append((future + (rewards[i] if action == "keep" else 0) - charge*cost,
                                (action, *rest)))
        return max(choices, key=lambda x: x[0])

    expected, actions = solve(0, 4)
    short = ("keep", "pass", *("keep" if x > cost else "skip" for x in rewards[2:]))
    if actions != short:
        raise ValueError("NF/NI disagreement")
    for seed in range(32):
        theta = 1 if seed >= 16 else -1
        used = sum(a not in ("skip", "pass") for a in actions)
        actual = sum(x for a, x in zip(actions, (*rewards[:3], theta)) if a == "keep") - cost*used
        if actual != expected:
            raise ValueError("private score mismatch")
        yield (seed, actions, actual, used, 3, 4-used, 0)


def priced_effect(channel, s, w, n):
    if channel not in ("I", "L", "X") or s not in STRENGTHS or (w, n) not in BUDGETS:
        raise ValueError("outside exact formula grid")
    g = F(1, 4)
    return (s if channel == "L" else 1) * max(F(0), (g if channel == "L" else g*s)-price(w,n)) / 2


def formula_grid():
    for budget, strength, channel in product(BUDGETS, STRENGTHS, "ILX"):
        yield (*budget, strength, channel, priced_effect(channel, strength, *budget))
