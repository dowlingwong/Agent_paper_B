"""Add. 83 item 4: boundary, tie and quantisation fixtures for the §4F comparators and the refit temperature.

CPU only. These pin the semantics the stage record states; they change no code.
"""
import math

import pytest

from r1.c3 import b4f_analysis as A
from r1.c3 import b4f_refit as ref


def _inference(low, high, theta=None):
    return {"estimable": True, "ci95": [low, high], "theta": (low + high) / 2 if theta is None else theta}


# ------------------------------------------------------------------ comparator boundaries (zero, +0.20)

def test_lower_bound_exactly_zero_contains_zero_and_is_not_above():
    zero = A._position(_inference(0.0, 0.5))["zero"]
    assert zero["contains_zero"] is True and zero["above_zero"] is False and zero["below_zero"] is False


def test_upper_bound_exactly_zero_contains_zero_and_is_not_below():
    zero = A._position(_inference(-0.5, 0.0))["zero"]
    assert zero["contains_zero"] is True and zero["below_zero"] is False and zero["above_zero"] is False


def test_lower_bound_exactly_at_margin_spans_it():
    margin = A._position(_inference(A.PRACTICAL_MARGIN, 0.9))["margin"]
    assert A.PRACTICAL_MARGIN == 0.20
    assert margin["above_margin"] is False and margin["spans_margin"] is True
    assert margin["interval_minus_margin"][0] == 0.0


def test_upper_bound_exactly_at_margin_spans_it():
    margin = A._position(_inference(-0.3, A.PRACTICAL_MARGIN))["margin"]
    assert margin["below_margin"] is False and margin["spans_margin"] is True


def test_one_quantum_above_the_margin_is_above():
    low = A._q(A.PRACTICAL_MARGIN + 1e-12)
    margin = A._position(_inference(low, 0.9))["margin"]
    assert margin["above_margin"] is True and margin["spans_margin"] is False


def test_quantisation_is_twelve_decimals_and_applies_before_the_comparison():
    assert A._q(0.2 + 4e-13) == 0.2 and A._q(-4e-13) == 0.0
    with pytest.raises(A.B4FAnalysisError):
        A._q(math.inf)


def test_non_estimable_inference_has_no_position():
    pos = A._position({"estimable": False, "ci95": None})
    assert pos["zero"] is None and pos["margin"] is None and pos["margin_value"] == 0.20


# ------------------------------------------------------------------ ties: equal K and P endpoints

def _roster_and_values(diffs):
    """diffs[task] = list of K-P differences, one per start; P is 0.5 throughout."""
    starts, values = [], {}
    seed = 1000
    for task in A.TASKS:
        for i, d in enumerate(diffs[task]):
            seed += 1
            starts.append({"task": task, "start_seed": seed, "campaign_id": f"{task}-{i}"})
            values[(task, seed, "P")] = 0.5
            values[(task, seed, "K")] = 0.5 + d
    return {"starts": starts}, values


def test_all_equal_pairs_in_one_task_make_the_primary_contrast_degenerate():
    diffs = {t: [0.1, 0.3, 0.2] for t in A.TASKS}
    tied = A.TASKS[0]
    diffs[tied] = [0.0, 0.0, 0.0]
    roster, values = _roster_and_values(diffs)
    doc = A._contrast(roster, values, "K", "P", role="primary")
    assert doc["status"] == "DEGENERATE" and doc["estimable"] is False
    assert doc["degenerate_tasks"] == [tied] and doc["ci95"] is None
    assert doc["position"]["zero"] is None
    row = next(r for r in doc["tasks"] if r["task"] == tied)
    assert row["zero_difference_pairs"] == 3 and row["degenerate"] is True


def test_some_equal_pairs_are_counted_but_do_not_change_the_estimate():
    diffs = {t: [0.0, 0.2, 0.4] for t in A.TASKS}
    roster, values = _roster_and_values(diffs)
    doc = A._contrast(roster, values, "K", "P", role="primary")
    assert doc["status"] == "OK" and doc["estimable"] is True
    assert all(r["zero_difference_pairs"] == 1 for r in doc["tasks"])
    assert doc["theta"] == A._q(0.2)


def test_a_missing_endpoint_blocks_planned_interpretation():
    diffs = {t: [0.1, 0.3, 0.2] for t in A.TASKS}
    roster, values = _roster_and_values(diffs)
    del values[(A.TASKS[1], roster["starts"][3]["start_seed"], "K")]
    doc = A._contrast(roster, values, "K", "P", role="primary")
    assert doc["status"] == "MISSING_ENDPOINT" and doc["estimable"] is False
    assert doc["missing_endpoint_starts"] == 1 and doc["ci95"] is None


# ------------------------------------------------------------------ temperature recurrence and ties

def test_flat_objective_ties_resolve_to_the_lowest_temperature():
    """Uniform logits make the loss identical at every T: each comparison ties (a <= b keeps the lower
    bracket) and the final min over (loss, T) picks the smallest T, the closed bound 0.05."""
    rows = [[0.0] * 12, [1.5] * 12]
    targets = [[1.0] + [0.0] * 11, [0.0] * 11 + [1.0]]
    assert ref.fit_temperature(rows, targets) == 0.05


def test_recurrence_evaluates_both_points_every_iteration(monkeypatch):
    calls = []
    real = ref._log_probs

    def counting(row, t):
        calls.append(t)
        return real(row, t)

    monkeypatch.setattr(ref, "_log_probs", counting)
    ref.fit_temperature([[0.0] * 11 + [2.0]], [[0.0] * 11 + [1.0]])
    assert len(calls) == 2 + 2 * 80 + 1  # both bounds, two golden-section points per update, midpoint
    assert min(calls) >= 0.05 and max(calls) <= 20.0
