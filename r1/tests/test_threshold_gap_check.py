"""Synthetic tests for the threshold-gap known-truth checker."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from r1.c3 import threshold_gap_check as T


@pytest.mark.parametrize("params", [
    (-1.0, 1.0, 1.0, 0.0, 0.0),
    (0.0, 1e-6, 1.0, 0.0, 1e-6),
    (-3.0, 1.0, 1.0, 0.0, -6.0),
    (-1.0, 1.0, 0.1, 0.5, 0.0),
    (-1.0, 1.0, 0.0, 0.0, 0.0),
])
def test_closed_form_quadrature_and_bound(params):
    mu, tau, sigma, pi, c = params
    closed = T.loss_closed_form(c, mu, tau, sigma, pi)
    quadrature = T.loss_quadrature(c, mu, tau, sigma, pi)
    bound = T.upper_bound(c, mu, tau, sigma, pi)
    assert closed == pytest.approx(quadrature, abs=1e-12, rel=1e-10)
    assert closed >= -1e-12
    assert closed <= bound + 1e-12
    assert T.loss_closed_form(T.oracle_threshold(mu, tau, sigma), mu, tau, sigma, pi) == pytest.approx(0.0, abs=1e-12)


def test_monte_carlo_matches_quadrature_and_bound():
    result = T.run_case("mc", -1.0, 1.0, 1.0, 0.0, 0.0, draws=200_000, seed=20261213)
    assert result["checks"]["monte_carlo"] is True
    assert result["checks"]["monte_carlo_bound"] is True
    assert result["monte_carlo"]["disagreements"] >= 100


def test_tiny_variance_relative_error_and_tail_ratio():
    result = T.run_case("tiny", 0.0, 1e-6, 1.0, 0.0, 1e-6, draws=100_000, seed=20261213)
    assert result["closed_quadrature_relative_error"] <= 1e-10
    assert result["tail_ratio"] is not None and result["tail_ratio"] >= 1.0


def test_inert_disagreements_exclude_inert_draws():
    result = T.run_case("inert", -1.0, 1.0, 1.0, 0.5, 0.0, draws=1_000_000, seed=20261213)
    assert result["monte_carlo"]["disagreements"] == 80319


def test_population_decomposition_and_zero_weight():
    result = T.population_decomposition()
    assert result["pass"] is True
    assert result["relative_error"] <= 1e-12
    zero = T.zero_weight_decomposition()
    assert result["zero_weight"] == zero
    assert zero["zero_weight"] is True
    assert zero["lhs"] == 0.0
    assert zero["rhs"] is None
    assert zero["pass"] is True


def test_degenerate_exact_tie_uses_strict_threshold_convention():
    result = T.tie_check()
    assert result["all_tied"] is True
    assert result["loss"] == 0.0
    assert result["oracle_keep"] is False and result["static_keep"] is False


def test_run_all_small_synthetic_draws():
    result = T.run_all(draws=100_000, seed=20261213)
    assert result["pass"] is True
    assert len(result["cases"]) == 10
    assert result["population"]["pass"] is True


def test_misspecification_is_labeled_outside_the_proposition():
    result = T.misspecification_stress(draws=100_000, seed=20261213)
    assert "outside" in result["label"]
    assert set(result) >= {"discrete", "student_t_noise", "label"}


def test_cli_refuses_to_overwrite(tmp_path: Path):
    out = tmp_path / "result.json"
    out.write_text("preserved\n")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        T.main(["--out", str(out), "--draws", "1000"])
    assert out.read_text() == "preserved\n"


def test_cli_writes_values_free_json(tmp_path: Path):
    out = tmp_path / "result.json"
    assert T.main(["--out", str(out), "--draws", "5000"]) == 0
    data = json.loads(out.read_text())
    assert data["schema"] == "r1_threshold_gap_known_truth/v1"
    assert data["pass"] is True
