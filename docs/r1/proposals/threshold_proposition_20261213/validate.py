"""Reproduce FREEZE.md from the repository root with PYTHONPATH=. and Python 3.11."""
import csv
from itertools import product
from math import exp, isfinite, pi, sqrt
from pathlib import Path
import sys

import numpy as np
from scipy.integrate import quad

from r1.c3 import rules

N = 500_000
FAILURES = []


def check(ok, label):
    if not ok:
        FAILURES.append(label)


def near(x, y):
    return abs(x - y) <= 1e-11 + 1e-11 * max(abs(x), abs(y))


def moments(mu, tau, sigma, p, a, c, shift):
    """Signed payoff of threshold a minus c. The stress row can be negative."""
    s = sqrt(tau**2 + sigma**2)
    variance = (tau * sigma / s)**2

    def integrand(h, power):
        f = exp(-0.5 * ((h - mu - shift) / s)**2) / (s * sqrt(2 * pi))
        m = mu + (tau / s)**2 * (h - mu - shift)
        if power == 2:
            payoff = variance + m**2
        elif shift:
            payoff = m if a < c else -m
        else:
            payoff = abs(m)
        return (1 - p) * f * payoff

    low, high = sorted((a, c))
    (loss, e1), (second, e2) = (
        quad(integrand, low, high, args=(k,), epsabs=1e-13, epsrel=1e-13)
        for k in (1, 2)
    )
    return loss, second, max(e1, e2)


def simulate(i, mu, tau, sigma, p, a, c, shift):
    rng = np.random.Generator(np.random.PCG64([20261213, i]))
    inert = rng.random(N) < p
    delta = mu + tau * rng.standard_normal(N)
    h = delta + sigma * rng.standard_normal(N) + shift
    delta[inert] = h[inert] = 0
    actions = (h > a).astype(int) - (h > c)
    payoff = delta * actions
    return (payoff.mean(), payoff.std(ddof=1) / sqrt(N),
            np.count_nonzero(actions), np.count_nonzero(payoff))


def measure(i, group, mu, tau, sigma, p, c, shift=0.0):
    a = float(rules.bayes_threshold(mu, tau, sigma))
    s = sqrt(tau**2 + sigma**2)
    w = (1 - p) * tau**2 / (2 * sqrt(2 * pi) * s**3)
    nominal = w * (a - c)**2
    params = p, mu, tau, sigma
    check(near(a, -mu * (sigma / tau)**2), (i, "threshold"))
    check(not rules.keep(a, mu, tau, sigma), (i, "tie"))
    check(rules.keep(np.nextafter(a, np.inf), mu, tau, sigma), (i, "strict"))
    loss, second, error = moments(mu, tau, sigma, p, a, c, shift)
    # A shift in the observed increment shifts both cutoffs on the original scale.
    value_diff = (1 - p) * (rules.value(a - shift, mu, tau, sigma)
                            - rules.value(c - shift, mu, tau, sigma))
    check(error <= 1e-10 and near(value_diff, loss), (i, "quadrature"))
    check(second >= loss**2 or near(second, loss**2), (i, "variance"))
    se = sqrt(max(0, second - loss**2) / N)
    mc, sample_se, switches, nonzero = simulate(i, mu, tau, sigma, p, a, c, shift)
    check(abs(mc - loss) <= 6 * se + 1e-11, (i, "MC"))
    if shift:
        check(mc < 0 and loss < 0 and a + shift == c, (i, "stress"))
    else:
        exact = rules.gap_exact(c, *params)
        lower, upper = rules.gap_bounds(c, *params)
        check(near(loss, exact) and near(nominal, upper), (i, "implementation"))
        check(0 <= loss and (loss <= upper or near(loss, upper))
              and (lower <= loss or near(lower, loss)), (i, "inequality"))
        check(rules.gap_exact(a, *params) == rules.gap_bounds(a, *params)[1] == 0
              and moments(mu, tau, sigma, p, a, a, 0)[0] == 0, (i, "oracle"))
        if c == a or p == 1:
            check(loss == nominal == mc == nonzero == 0, (i, "zero"))
        if group in ("tail_left", "tail_right"):
            check(upper > 10 * loss > 0, (i, "tail"))
    row = dict(i=i, group=group, mu=mu, tau=tau, sigma=sigma, p=p, shift=shift,
               t=a, c=c, w=w, proxy=nominal, loss=loss, value_diff=value_diff,
               quad_error=error, mc=mc, se=se, sample_se=sample_se, switches=switches,
               nonzero=nonzero, sparse=int(nonzero < 100),
               unresolved=int(se > 0 and abs(loss) <= 6 * se + 1e-11))
    check(all(isfinite(v) for k, v in row.items() if k != "group"), (i, "finite"))
    return row


def decompose(name, rows, probs, c):
    weighted = [(r["w"] * q, r["t"]) for r, q in zip(rows, probs, strict=True)]
    mass = sum(w for w, t in weighted)
    direct = sum(w * (t - c)**2 for w, t in weighted)
    if mass:
        center = sum(w * t for w, t in weighted) / mass
        var = sum(w * (t - center)**2 for w, t in weighted) / mass
        offset = (center - c)**2
        total = mass * (var + offset)
    else:
        center = var = offset = None
        total = 0
    check(near(direct, total), (name, "decomposition"))
    return dict(group=name, c=c, mass=mass, center=center, variance=var,
                offset_squared=offset, direct=direct, decomposed=total)


def main(out):
    out.mkdir()
    rows, groups = [], []
    grid = product((0.5, 1, 2), (0, 0.75), (0.5, 1), (0, 1), (-1, 0, 1))
    for j, (sigma, p, tau, d, c) in enumerate(grid):
        for t in (-d, d):
            mu = -t * (tau / sigma)**2
            rows.append(measure(len(rows), j, mu, tau, sigma, p, c))
            check(rows[-1]["t"] == t, (j, "grid"))
        pair = decompose(j, rows[-2:], [0.5, 0.5], c)
        check(pair["center"] == 0 and pair["variance"] == d**2, (j, "pair"))
        groups.append(pair)
    for args in [
        ("no_noise", 1, 1, 0, 0.25, 1),
        ("tiny", -1e-8, 1e-4, 1, 0.25, 0),
        ("tail_right", 0, 1, 1, 0, 12),
        ("tail_left", 0, 1, 1, 0, -12),
        ("inert", 1, 1, 1, 1, 1),
        ("figure", 1, 1, 1, 0, 1),
        ("stress", 1, 1, 1, 0, 1, 2),
    ]:
        rows.append(measure(len(rows), *args))
    groups.append(decompose("unequal", [rows[i] for i in (144, 145, 146, 148)],
                            [0.1, 0.2, 0.3, 0.4], 1))
    groups.append(decompose("zero", [rows[148]], [1], 1))
    check(rows[148]["switches"] == N, "inert disagreement")
    try:
        rules.bayes_threshold(1, 0, 1)
    except ValueError:
        pass
    else:
        check(False, "tau=0 accepted")
    for filename, records in [("types.csv", rows), ("groups.csv", groups)]:
        with (out / filename).open("x", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
    print(f"{len(rows)} types, {len(groups)} decompositions, failures: {FAILURES}")
    return int(bool(FAILURES))


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
