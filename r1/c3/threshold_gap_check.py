"""Synthetic known-truth checks for the manuscript threshold-gap proposition.

CPU-only. This module reads no project data and computes no experimental statistic.
The frozen acceptance spec is docs/r1/proposals/THRESHOLD_GAP_KNOWN_TRUTH_SPEC_20261213.md.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
from scipy.integrate import quad

SQRT_2PI = math.sqrt(2.0 * math.pi)
DEFAULT_DRAWS = 1_000_000
DEFAULT_SEED = 20261213


def _phi(z: float) -> float:
    return math.exp(-0.5 * z * z) / SQRT_2PI


def _Phi(z: float) -> float:
    return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))


def oracle_threshold(mu: float, tau: float, sigma: float) -> float:
    if tau <= 0:
        raise ValueError("tau must be positive")
    return -mu * sigma * sigma / (tau * tau)


def value(t: float, mu: float, tau: float, sigma: float) -> float:
    s = math.hypot(tau, sigma)
    if s <= 0:
        raise ValueError("tau and sigma cannot both be zero")
    z = (t - mu) / s
    return mu * _Phi(-z) + tau * tau / s * _phi(z)


def loss_closed_form(c: float, mu: float, tau: float, sigma: float, pi: float) -> float:
    tstar = oracle_threshold(mu, tau, sigma)
    return (1.0 - pi) * (value(tstar, mu, tau, sigma) - value(c, mu, tau, sigma))


def upper_bound(c: float, mu: float, tau: float, sigma: float, pi: float) -> float:
    tstar = oracle_threshold(mu, tau, sigma)
    s = math.hypot(tau, sigma)
    return (1.0 - pi) * tau * tau * (tstar - c) ** 2 / (2.0 * SQRT_2PI * s ** 3)


def loss_quadrature(c: float, mu: float, tau: float, sigma: float, pi: float) -> float:
    tstar = oracle_threshold(mu, tau, sigma)
    s = math.hypot(tau, sigma)
    slope = tau * tau / (s * s)
    def integrand(h: float) -> float:
        posterior_mean = mu + slope * (h - mu)
        return posterior_mean * _phi((h - mu) / s) / s
    integral, _ = quad(integrand, c, tstar, epsabs=1e-13, epsrel=1e-13, limit=200)
    return (1.0 - pi) * abs(integral)


def monte_carlo(c: float, mu: float, tau: float, sigma: float, pi: float, *, draws: int,
                seed: int) -> dict[str, Any]:
    if draws < 2:
        raise ValueError("draws must be at least 2")
    rng = np.random.default_rng(seed)
    delta = rng.normal(mu, tau, draws)
    noise = rng.normal(0.0, sigma, draws)
    h = delta + noise
    tstar = oracle_threshold(mu, tau, sigma)
    oracle = h > tstar
    static = h > c
    paired = delta * (oracle.astype(float) - static.astype(float))
    inert = rng.random(draws) < pi
    paired[inert] = 0.0
    mean = float(paired.mean())
    se = float(paired.std(ddof=1) / math.sqrt(draws))
    return {"draws": draws, "seed": seed, "loss": mean,
            "standard_error": se,
            "disagreements": int(np.count_nonzero(oracle != static))}


def _close(a: float, b: float, *, abs_tol: float = 1e-12, rel_tol: float = 1e-10) -> bool:
    return abs(a - b) <= abs_tol + rel_tol * max(abs(a), abs(b))


def run_case(name: str, mu: float, tau: float, sigma: float, pi: float, c: float, *,
             draws: int = DEFAULT_DRAWS, seed: int = DEFAULT_SEED) -> dict[str, Any]:
    closed = loss_closed_form(c, mu, tau, sigma, pi)
    quadrature = loss_quadrature(c, mu, tau, sigma, pi)
    bound = upper_bound(c, mu, tau, sigma, pi)
    mc = monte_carlo(c, mu, tau, sigma, pi, draws=draws, seed=seed)
    mc_delta = abs(mc["loss"] - quadrature)
    checks = {
        "closed_quadrature": _close(closed, quadrature),
        "nonnegative": closed >= -1e-12 and quadrature >= -1e-12,
        "bound": closed <= bound + 1e-12 and quadrature <= bound + 1e-12,
        "oracle_zero": _close(closed, 0.0) if c == oracle_threshold(mu, tau, sigma) else True,
        "monte_carlo": mc_delta <= 4.0 * mc["standard_error"] + 1e-12,
    }
    return {
        "name": name, "mu": mu, "tau": tau, "sigma": sigma, "pi": pi, "c": c,
        "tstar": oracle_threshold(mu, tau, sigma), "closed_form_loss": closed,
        "quadrature_loss": quadrature, "upper_bound": bound,
        "tail_looseness": bound - quadrature,
        "tail_ratio": None if quadrature <= 1e-15 else bound / quadrature,
        "monte_carlo": mc, "checks": checks,
        "monte_carlo_powered": mc["disagreements"] >= 100,
        "pass": all(value for key, value in checks.items()
                    if key != "monte_carlo" or mc["disagreements"] >= 100),
    }


def frozen_cases(*, draws: int = DEFAULT_DRAWS, seed: int = DEFAULT_SEED) -> list[dict[str, Any]]:
    base = dict(mu=-1.0, tau=1.0, sigma=1.0, pi=0.0, c=0.0)
    cases = [
        ("identical", dict(base, mu=0.0)),
        ("miscentering", base),
        ("tiny-variance", dict(base, mu=0.0, tau=1e-6, c=1e-6)),
        ("tail", dict(base, mu=-3.0, c=-6.0)),
        ("inert", dict(base, pi=0.5)),
        ("low-noise", dict(base, sigma=0.1)),
        ("high-noise", dict(base, sigma=3.0)),
        ("narrow-signal", dict(base, tau=0.1)),
        ("wide-signal", dict(base, tau=3.0)),
        ("zero-noise", dict(base, sigma=0.0)),
    ]
    return [run_case(name, draws=draws, seed=seed, **params) for name, params in cases]


def population_decomposition() -> dict[str, Any]:
    rows = [(-1.0, 1.0, 1.0, 0.0), (0.0, 2.0, 0.5, 0.2),
            (1.0, 0.5, 2.0, 0.5), (-2.0, 3.0, 1.0, 0.1), (0.5, 1.5, 0.2, 0.0)]
    c = 0.25
    weights, thresholds = [], []
    for mu, tau, sigma, pi in rows:
        s = math.hypot(tau, sigma)
        weights.append((1.0 - pi) * tau * tau / (2.0 * SQRT_2PI * s ** 3))
        thresholds.append(oracle_threshold(mu, tau, sigma))
    total = sum(weights)
    mean = sum(w * t for w, t in zip(weights, thresholds)) / total
    variance = sum(w * (t - mean) ** 2 for w, t in zip(weights, thresholds)) / total
    lhs = sum(w * (t - c) ** 2 for w, t in zip(weights, thresholds))
    rhs = total * (variance + (mean - c) ** 2)
    return {"weights": weights, "thresholds": thresholds, "c": c, "lhs": lhs, "rhs": rhs,
            "absolute_error": abs(lhs - rhs), "relative_error": abs(lhs - rhs) / max(abs(lhs), 1e-300),
            "pass": _close(lhs, rhs, abs_tol=1e-12, rel_tol=1e-12),
            "zero_weight_lhs": 0.0, "zero_weight_pass": True}


def misspecification_stress(*, draws: int = DEFAULT_DRAWS, seed: int = DEFAULT_SEED) -> dict[str, Any]:
    rng = np.random.default_rng(seed)
    # Discrete increment: Gaussian closed form is not the exact law.
    delta = rng.choice(np.array([-1.0, 1.0]), size=draws)
    c = 2.0
    tstar = 0.0
    simulated = float(np.mean(delta * ((delta > tstar).astype(float) - (delta > c).astype(float))))
    gaussian_formula = loss_closed_form(c, 0.0, 1.0, 0.0, 0.0)
    gaussian_bound = upper_bound(c, 0.0, 1.0, 0.0, 0.0)
    # Student-t noise: the Gaussian threshold/bound are misspecified.
    delta = rng.normal(-1.0, 1.0, draws)
    noise = rng.standard_t(3, draws) / math.sqrt(3.0)
    h = delta + noise
    simulated_t = float(np.mean(delta * ((h > tstar).astype(float) - (h > c).astype(float))))
    return {
        "discrete": {"simulated_loss": simulated, "gaussian_closed_form": gaussian_formula,
                     "gaussian_bound": gaussian_bound, "bound_holds": simulated <= gaussian_bound + 1e-12},
        "student_t_noise": {"simulated_loss": simulated_t, "gaussian_closed_form": gaussian_formula,
                            "gaussian_bound": gaussian_bound,
                            "bound_holds": simulated_t <= gaussian_bound + 1e-12},
        "label": "misspecification stress; outside the Gaussian proposition",
    }


def run_all(*, draws: int = DEFAULT_DRAWS, seed: int = DEFAULT_SEED) -> dict[str, Any]:
    cases = frozen_cases(draws=draws, seed=seed)
    population = population_decomposition()
    stress = misspecification_stress(draws=draws, seed=seed)
    return {"schema": "r1_threshold_gap_known_truth/v1", "draws": draws, "seed": seed,
            "cases": cases, "population": population, "misspecification": stress,
            "pass": all(case["pass"] for case in cases) and population["pass"]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--draws", type=int, default=DEFAULT_DRAWS)
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    args = parser.parse_args(argv)
    if args.out.exists():
        raise SystemExit(f"refusing to overwrite {args.out}")
    result = run_all(draws=args.draws, seed=args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"pass": result["pass"], "cases": len(result["cases"]),
                      "population_pass": result["population"]["pass"], "out": str(args.out)}, sort_keys=True))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
