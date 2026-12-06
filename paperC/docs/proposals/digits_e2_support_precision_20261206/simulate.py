"""Desk-only planning from published aggregate summaries and generated draws."""

import argparse
import csv
from itertools import product
import sys

import numpy as np
from scipy.stats import binom, t

from paperc.statistics import ALPHA, et0_margin

DRAWS = 12_000
SEED = 20261206
DELTA = et0_margin(0.006613)
# Published across the 24 root means and within two replicates respectively.
BETWEEN_MEANS = 5.330089980869569e-6
WITHIN_REPLICATES = 1.0144909392500012e-5
ROOT_VARIANCE = BETWEEN_MEANS - WITHIN_REPLICATES / 2
SAMPLE_SIZES = (24, 48, 96, 192, 384, 600)
EFFECTS = (-DELTA, 0.0, DELTA / 2, DELTA, 1.5 * DELTA)


def conditional_sd(tie_mass, continuation_multiplier, pairing):
    """Scale variance around the pilot proxy, conditional on a non-tie."""
    marginal_variance = (
        ROOT_VARIANCE + continuation_multiplier * WITHIN_REPLICATES
    ) * (1 - pairing) / (1 - 0.5)
    return np.sqrt(marginal_variance / (1 - tie_mass))


def simulated_power(n, tie_mass, continuation_multiplier, pairing):
    # Common random numbers make differences across scenarios easier to inspect.
    rng = np.random.default_rng(SEED + n)
    non_tie = rng.random((DRAWS, n)) >= tie_mass
    differences = rng.normal(
        scale=conditional_sd(tie_mass, continuation_multiplier, pairing),
        size=(DRAWS, n),
    )
    differences *= non_tie
    # The intercept in an OLS regression on sample-centered start score is
    # identically this row mean. Use marginal paired variance across new roots.
    critical = t.isf(ALPHA, n - 1)
    for effect in EFFECTS:
        # Analysts vary the unconditional effect, leaving ties exactly zero.
        sample = differences + non_tie * (effect / (1 - tie_mass))
        mean = sample.mean(axis=1)
        half = critical * sample.std(axis=1, ddof=1) / np.sqrt(n)
        usable = half > 0
        lower = mean - half
        upper = mean + half
        yield (
            effect,
            float(np.mean(usable & (lower > 0))),
            float(np.mean(usable & (lower > -DELTA) & (upper < DELTA))),
            float(np.mean(usable & (lower > -DELTA / 2) & (upper < DELTA / 2))),
            float(np.median(half)),
            float(np.quantile(half, 0.9)),
            float(np.mean(usable & (lower <= effect) & (upper >= effect))),
            float(np.mean(~usable)),
        )


def power_rows():
    for tie_mass, continuation_multiplier, pairing, n in product(
        (0.0, 10 / 48, 0.4), (0.5, 1.0, 2.0), (0.0, 0.5, 0.75), SAMPLE_SIZES
    ):
        for result in simulated_power(n, tie_mass, continuation_multiplier, pairing):
            yield (n, tie_mass, continuation_multiplier, pairing, *result)


def support_probability(roots, state_probability, keep_probability):
    """Chance of >=30 roots per action, with at most one eligible row per root."""
    visits = np.arange(60, roots + 1)
    conditional = binom.cdf(visits - 30, visits, keep_probability) - binom.cdf(
        29, visits, keep_probability
    )
    return float(binom.pmf(visits, roots, state_probability) @ conditional)


def support_rows():
    for roots, state, keep in product(
        (240, 480), (0.05, 0.10, 0.20, 0.40), (0.05, 0.125, 0.25, 0.5)
    ):
        yield roots, state, keep, support_probability(roots, state, keep)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("power", "support"))
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, delimiter="\t", lineterminator="\n")
    if args.table == "power":
        writer.writerow((
            "pairs", "tie_mass", "continuation_multiplier", "pairing", "effect",
            "superiority", "tost", "tost_half_margin", "ci_half_width_median",
            "ci_half_width_p90", "ci_coverage", "unresolved_variance",
        ))
        rows = power_rows()
    else:
        writer.writerow(("fit_roots", "state_probability", "keep_probability", "joint_count_probability"))
        rows = support_rows()
    for row in rows:
        writer.writerow([f"{value:.8g}" for value in row])


if __name__ == "__main__":
    main()
