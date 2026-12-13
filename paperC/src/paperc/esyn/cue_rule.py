"""Stateless v3 controller. No access to generators, identities or scorer."""
from fractions import Fraction


def decide(beta, *, m, w, n, x_I, x_L, x_X):
    if (w, n) not in ((1,1),(2,2),(2,3),(2,4)) or len(beta) != 3:
        raise ValueError("invalid dimensions")
    if any(type(x) is not Fraction for x in (*beta, m, x_I, x_L, x_X)):
        raise ValueError("rational inputs only")
    effect = sum(a*b for a,b in zip(beta,(x_I,x_L,x_X)))
    return effect, int(m+effect > 0)
