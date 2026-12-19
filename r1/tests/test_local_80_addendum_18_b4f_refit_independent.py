"""Independent Local review tests for §4F refit primitives at 53839ac38.

Synthetic fixtures only; no study data, GPU, fit, refit or protected read.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path
import random
from types import SimpleNamespace

import numpy as np
import pytest

from r1.c3 import b4f_refit as ref
from r1.c3.b4f_executor import _B4FLimitedPrior
from r1.c3.train.metrics import mean_rps


def _onehot(k: int) -> tuple[float, ...]:
    return tuple(1.0 if i == k else 0.0 for i in range(12))


UNIFORM = tuple(1.0 / 12 for _ in range(12))
NONUNIFORM = (0.25, 0.20, 0.15, 0.10, 0.10, 0.05,
              0.05, 0.05, 0.03, 0.01, 0.01, 0.0)


# ---------- temperature solver: independent flat, boundary, interior, invalid ----------

def test_flat_objective_returns_exact_lower_endpoint():
    # Equal logits give the same log-softmax for every temperature, so the
    # objective is exactly constant even for a strongly nonuniform target.
    assert ref.fit_temperature([[0.85] * 12], [NONUNIFORM]) == 0.05
    assert ref.fit_temperature([[0.85] * 12, [-2.4] * 12],
                               [NONUNIFORM, _onehot(3)]) == 0.05


def test_lower_boundary_is_exact_endpoint():
    logits = [[6.0] + [-1.5] * 11]
    target = [_onehot(0)]
    assert ref.fit_temperature(logits, target) == 0.05


def test_upper_boundary_is_exact_endpoint():
    logits = [[0.0, 0.11, -0.07, 0.23, -0.19, 0.05,
               0.31, -0.02, 0.14, -0.11, 0.08, 0.02]]
    assert ref.fit_temperature(logits, [UNIFORM]) == 20.0


def test_analytic_interior_two_over_log_eleven():
    # Gap 2 with y0 = 1/2 and eleven symmetric remaining classes:
    # p0 = e^(2/T) / (e^(2/T) + 11) = 1/2 => T = 2/log(11).
    # The common level 0.4 shifts all logits without changing the softmax.
    logits = [[0.4] + [-1.6] * 11]
    target = [[0.5] + [1.0 / 22] * 11]
    expected = 2.0 / math.log(11.0)
    got = ref.fit_temperature(logits, target)
    assert 0.05 < got < 20.0
    assert got == pytest.approx(expected, abs=1e-7)


def test_solver_evaluates_both_endpoints_all_updates_and_final_midpoint(monkeypatch):
    seen = []
    original = ref._log_probs

    def recording(row, temperature):
        seen.append(temperature)
        return original(row, temperature)

    monkeypatch.setattr(ref, "_log_probs", recording)
    logits = [[0.4] + [-1.6] * 11]
    target = [[0.5] + [1.0 / 22] * 11]
    chosen = ref.fit_temperature(logits, target)
    assert len(seen) == 2 + 2 * 80 + 1
    assert seen[0] == 0.05
    assert seen[1] == 20.0
    assert all(0.05 <= t <= 20.0 for t in seen)
    assert seen.count(0.05) >= 1 and seen.count(20.0) >= 1
    assert chosen in seen


def test_analytic_interior_second_configuration():
    # Gap 3 and y0 = 0.8: e^(3/T) = 11 * 0.8 / 0.2 = 44,
    # T = 3 / log(44), independent of the common logit shift.
    logits = [[-0.7] + [-3.7] * 11]
    target = [[0.8] + [0.2 / 11] * 11]
    expected = 3.0 / math.log(44.0)
    got = ref.fit_temperature(logits, target)
    assert 0.05 < got < 20.0
    assert got == pytest.approx(expected, abs=1e-7)


@pytest.mark.parametrize("bad", [
    [0.0] * 11,
    [0.0] * 13,
    [0.0, True, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    [0.0] * 5 + [math.nan] + [0.0] * 6,
    [0.0] * 5 + [math.inf] + [0.0] * 6,
    [0.0] * 5 + [-math.inf] + [0.0] * 6,
    [0.0] * 5 + ["1.0"] + [0.0] * 6,
    [0.0] * 5 + [None] + [0.0] * 6,
    [0.0] * 5 + [1 + 2j] + [0.0] * 6,
    [],
])
def test_bad_logit_rows_rejected(bad):
    with pytest.raises(ValueError):
        ref.fit_temperature([bad], [UNIFORM])
    with pytest.raises(ValueError):
        ref.fit_temperature([UNIFORM], [bad])


@pytest.mark.parametrize("bad_target", [
    [-0.01, 1.01] + [0.0] * 10,
    [0.5] + [0.0] * 11,
    [0.5] * 12,
    [0.0] * 12,
    [math.nan] + [0.0] * 11,
    [math.inf] + [0.0] * 11,
    [True] + [0.0] * 11,
    [0.0] * 11,
])
def test_bad_target_distributions_rejected(bad_target):
    with pytest.raises(ValueError):
        ref.fit_temperature([[0.0] * 12], [bad_target])


def test_empty_or_mismatched_calibration_rejected():
    for logits, targets in [([], []), ([[0.0] * 12], []),
                            ([], [UNIFORM]),
                            ([[0.0] * 12], [UNIFORM, UNIFORM])]:
        with pytest.raises(ValueError):
            ref.fit_temperature(logits, targets)


@pytest.mark.parametrize("positive_index", [0, 1])
def test_nonfinite_objective_rejected(positive_index):
    logits = [[1.55e308] + [-1.55e308] + [0.0] * 10]
    target = [_onehot(positive_index)]
    with pytest.raises(ValueError):
        ref.fit_temperature(logits, target)


# ---------- updates, weights, checkpoints, RPS, once-only server scaling ----------

def _expected_schedule(n: int):
    steps = (n + 15) // 16
    warmup = (steps + 3) // 4
    checks = {0}
    for epoch in range(5):
        for quarter in range(1, 5):
            checks.add(epoch * steps + (quarter * steps + 3) // 4)
    return steps, warmup, tuple(sorted(checks))


@pytest.mark.parametrize("n", [1, 3, 15, 16, 17, 32, 33, 48, 63, 64, 65, 100, 257])
def test_schedule_independent_formula(n):
    assert ref.schedule(n) == _expected_schedule(n)


@pytest.mark.parametrize("bad", [0, -1, -16, True, False, 1.0, 16.0, "16", None])
def test_schedule_rejects_nonpositive_or_noninteger(bad):
    with pytest.raises(ValueError):
        ref.schedule(bad)


def test_microbatches_explicit_partial_batch_weights():
    assert list(ref.microbatches(19)) == [
        ((0, 8, 0.5), (8, 16, 0.5)),
        ((16, 19, 1.0),),
    ]
    assert list(ref.microbatches(25)) == [
        ((0, 8, 0.5), (8, 16, 0.5)),
        ((16, 24, 8.0 / 9), (24, 25, 1.0 / 9)),
    ]
    assert list(ref.microbatches(40)) == [
        ((0, 8, 0.5), (8, 16, 0.5)),
        ((16, 24, 0.5), (24, 32, 0.5)),
        ((32, 40, 1.0),),
    ]


@pytest.mark.parametrize("n", [1, 5, 9, 15, 16, 17, 31, 32, 33, 47, 49, 100])
def test_microbatches_cover_one_epoch_with_actual_count_weights(n):
    groups = list(ref.microbatches(n))
    steps = (n + 15) // 16
    assert len(groups) == steps
    seen = []
    for step, batch in enumerate(groups):
        start, end = 16 * step, min(16 * step + 16, n)
        expected_groups = tuple(
            (i, min(i + 8, end), min(8, end - i) / (end - start))
            for i in range(start, end, 8))
        assert batch == expected_groups
        assert math.isclose(sum(w for _, _, w in batch), 1.0,
                            rel_tol=0.0, abs_tol=1e-15)
        count = 0
        for a, b, w in batch:
            assert 0 < b - a <= 8
            assert w == pytest.approx((b - a) / (end - start), abs=0.0)
            seen.extend(range(a, b))
            count += b - a
        assert count == end - start
    assert seen == list(range(n))


def test_checkpoint_selection_strict_earliest_and_patience():
    assert ref.select_checkpoint([(0, 0.42), (1, 0.37), (2, 0.37),
                                  (3, 0.35)]) == 3
    assert ref.select_checkpoint([(0, 0.21), (1, 0.19), (2, 0.19)]) == 1
    # Two stale checks stop consumption; a later better value is not consumed.
    assert ref.select_checkpoint([(0, 0.50), (1, 0.55), (2, 0.55),
                                  (3, 0.01)]) == 0
    # A tie counts as one stale check and a later strict decrease resets it.
    assert ref.select_checkpoint([(0, 0.50), (1, 0.50), (2, 0.40)]) == 2
    assert ref.select_checkpoint([(0, 1.00), (1, 1.10), (2, 0.90),
                                  (3, 0.90), (4, 0.80)]) == 4
    assert ref.select_checkpoint(iter([(0, 0.30), (1, 0.29)])) == 1


def test_checkpoint_selection_rejects_invalid_histories():
    for obs in [[], [(1, 0.5)], [(0, 0.5), (0, 0.4)],
                [(0, 0.5), (2, 0.4), (1, 0.3)],
                [(False, 0.5)], [(0.0, 0.5)], [("0", 0.5)],
                [(0, math.nan)], [(0, math.inf)], [(0, -math.inf)]]:
        with pytest.raises(ValueError):
            ref.select_checkpoint(obs)


def test_validation_rps_exact_analytic_cases():
    assert ref.validation_rps([_onehot(0)], [_onehot(0)]) == 0.0
    assert ref.validation_rps([UNIFORM], [UNIFORM]) == 0.0
    assert ref.validation_rps([_onehot(0)], [_onehot(1)]) == 1.0
    expected_brier_only = 0.5 * ((1.0 / 12 - 1.0) ** 2)
    assert ref.validation_rps([UNIFORM], [_onehot(0)]) == pytest.approx(
        expected_brier_only, abs=1e-15)
    # p all inert; y uniform over ordered bins 1..11.
    ordinal = sum((i / 11.0) ** 2 for i in range(1, 11)) / 10.0
    expected_ordinal = 0.5 * ((1.0 - 1.0 / 12) ** 2
                              + (11.0 / 12) * ordinal)
    assert ref.validation_rps([_onehot(0)], [UNIFORM]) == pytest.approx(
        expected_ordinal, abs=1e-15)


def test_validation_rps_uses_one_e_minus_eight_floor_and_matches_metrics():
    # Non-inert mass 1e-9 is below the 1e-8 floor, so conditional(p) = (0.1, 0, ...).
    p = tuple([1.0 - 1e-9, 1e-9] + [0.0] * 10)
    y = _onehot(1)
    expected = 0.5 * ((1.0 - 1e-9) ** 2 + 0.81)
    assert ref.validation_rps([p], [y]) == pytest.approx(expected, abs=1e-15)
    assert ref.validation_rps([p], [y]) == pytest.approx(
        mean_rps([p], [y]), abs=1e-15)

    rng = random.Random(18018)  # synthetic fixtures only

    def draw_row():
        if rng.random() < 0.25:
            coords = [0.0] * 12
            for idx in rng.sample(range(12), rng.choice([1, 2, 3])):
                coords[idx] = rng.random()
        else:
            coords = [rng.random() for _ in range(12)]
        total = math.fsum(coords)
        return tuple(v / total for v in coords)

    for _ in range(40):
        rows = [draw_row() for _ in range(rng.randint(1, 5))]
        labels = [draw_row() for _ in rows]
        assert ref.validation_rps(rows, labels) == pytest.approx(
            mean_rps(rows, labels), abs=5e-15)


def test_validation_rps_rejects_empty_or_mismatched_or_invalid():
    for pred, target in [([], []), ([UNIFORM], []), ([], [UNIFORM]),
                         ([UNIFORM], [UNIFORM, UNIFORM])]:
        with pytest.raises(ValueError):
            ref.validation_rps(pred, target)
    for bad in ([1.0] * 12, [-0.01, 1.01] + [0.0] * 10,
                [math.nan] + [0.0] * 11, [0.0] * 11):
        with pytest.raises(ValueError):
            ref.validation_rps([bad], [UNIFORM])
        with pytest.raises(ValueError):
            ref.validation_rps([UNIFORM], [bad])


def test_distribution_one_e_minus_twelve_boundary_without_rescaling():
    within = tuple([1.0 + 5e-13] + [0.0] * 11)
    assert abs(math.fsum(within) - 1.0) <= 1e-12
    assert ref.distribution(within) == tuple(map(float, within))
    ordinary = (0.2,) + tuple(0.8 / 11 for _ in range(11))
    assert ref.distribution(ordinary) == tuple(map(float, ordinary))


@pytest.mark.parametrize("bad", [
    tuple([1.0 + 2e-12] + [0.0] * 11),
    tuple([1.0 - 2e-12] + [0.0] * 11),
    tuple([-1e-15, 1.0 + 1e-15] + [0.0] * 10),
    tuple([0.0] * 12),
    tuple([0.0] * 11),
    tuple([0.0] * 13),
    tuple([math.nan] + [0.0] * 11),
    tuple([math.inf] + [0.0] * 11),
    tuple([True] + [0.0] * 11),
])
def test_distribution_rejects_invalid_rows(bad):
    with pytest.raises(ValueError):
        ref.distribution(bad)


def test_server_probs_single_temperature_scaling_and_bounds():
    logits = [0.8] + [-0.4] * 11
    temperature = 0.75
    got = ref.server_probs(logits, temperature)
    assert len(got) == 12
    assert all(math.isfinite(v) and v >= 0.0 for v in got)
    assert abs(math.fsum(got) - 1.0) <= 1e-12
    p0 = 1.0 / (1.0 + 11.0 * math.exp(-1.2 / temperature))
    assert got[0] == pytest.approx(p0, rel=1e-13, abs=1e-15)
    assert got[1] == pytest.approx((1.0 - p0) / 11.0, rel=1e-13, abs=1e-15)
    # Exact endpoints accepted; interior and monotone behaviour checked.
    for t in (0.05, 1.0, 3.7, 20.0):
        probs = ref.server_probs([0.3, -0.4, 1.1, 0.0] * 3, t)
        assert len(probs) == 12
        assert abs(math.fsum(probs) - 1.0) <= 1e-12
    flat = ref.server_probs([0.27] * 12, 3.3)
    assert all(v == pytest.approx(1.0 / 12, abs=1e-15) for v in flat)


@pytest.mark.parametrize("bad_t", [0.049999, 20.000001, 0.0, -1.0,
                                   math.nan, math.inf, -math.inf, True, False])
def test_server_probs_rejects_invalid_temperature(bad_t):
    with pytest.raises(ValueError):
        ref.server_probs([0.0] * 12, bad_t)


@pytest.mark.parametrize("bad_logits", [
    [0.0] * 11,
    [0.0] * 13,
    [0.0] * 4 + [math.nan] + [0.0] * 7,
    [0.0] * 4 + [math.inf] + [0.0] * 7,
    [0.0] * 4 + [True] + [0.0] * 7,
    [0.0] * 4 + ["0.0"] + [0.0] * 7,
])
def test_server_probs_rejects_invalid_logits(bad_logits):
    with pytest.raises(ValueError):
        ref.server_probs(bad_logits, 1.0)


def test_dispatch_validates_once_without_rescaling():
    valid = tuple([1.0 + 5e-13] + [0.0] * 11)
    record = {}
    response = SimpleNamespace(probs=valid)

    class Prior:
        def forecast(self, *args, **kwargs):
            record["args"] = args
            record["kwargs"] = kwargs
            return response

        def sidecar_forecast(self, *args, **kwargs):
            raise AssertionError("dispatch must not bypass prior.forecast")

    prior = Prior()
    returned = ref.dispatch(prior, 17, arm="K", price=0.1)
    assert returned is response
    assert returned.probs is valid
    assert record == {"args": (17,), "kwargs": {"arm": "K", "price": 0.1}}


def test_dispatch_charges_limited_prior_once_and_rejects_bad_probs():
    valid = (0.25,) + tuple(0.75 / 11 for _ in range(11))
    calls = []

    class Limits:
        def sidecar_forecast(self):
            calls.append("charged")

    inner = SimpleNamespace(forecast=lambda *a, **k: SimpleNamespace(probs=valid))
    prior = _B4FLimitedPrior(inner, Limits())
    result = ref.dispatch(prior, "prompt")
    assert result.probs == valid
    assert calls == ["charged"]

    for bad in ([1.0 + 2e-12] + [0.0] * 11,
                [-1e-15, 1.0 + 1e-15] + [0.0] * 10,
                [math.nan] * 12,
                [0.0] * 11,
                [True] + [0.0] * 11):
        seen = []

        class BadPrior:
            def forecast(self, *args, **kwargs):
                seen.append(1)
                return SimpleNamespace(probs=bad)

        with pytest.raises(ValueError):
            ref.dispatch(BadPrior())
        assert len(seen) == 1


# ---------- initialization and signed production identity ----------

def test_initialize_fit_sets_seed_fp32_determinism_and_no_tf32(monkeypatch):
    class Cudnn:
        benchmark = True
        deterministic = False
        allow_tf32 = True

    class Matmul:
        allow_tf32 = True

    class Backends:
        def __init__(self):
            self.cudnn = Cudnn()
            self.cuda = SimpleNamespace(matmul=Matmul())

    class FakeTorch:
        float32 = object()

        def __init__(self):
            self.seed = None
            self.dtype = None
            self.deterministic = None
            self.backends = Backends()

        def manual_seed(self, seed):
            self.seed = seed

        def set_default_dtype(self, dtype):
            self.dtype = dtype

        def use_deterministic_algorithms(self, flag):
            self.deterministic = flag

    old_random = random.getstate()
    old_numpy = np.random.get_state()
    try:
        torch = FakeTorch()
        ref.initialize_fit(torch)
        assert torch.seed == 0
        assert torch.dtype is torch.float32
        assert torch.deterministic is True
        assert torch.backends.cudnn.benchmark is False
        assert torch.backends.cudnn.deterministic is True
        assert torch.backends.cudnn.allow_tf32 is False
        assert torch.backends.cuda.matmul.allow_tf32 is False
        expected_py = random.Random(0).random()
        assert random.random() == expected_py
        assert np.random.rand() == np.random.RandomState(0).rand()
    finally:
        random.setstate(old_random)
        np.random.set_state(old_numpy)


def test_signed_executor_digest_and_candidate_hashes():
    root = Path(__file__).resolve().parents[2]
    digests = {
        "r1/c3/b4f_executor.py":
            "41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b",
        "r1/c3/b4f_refit.py":
            "81432c73c140cf316b172fe560d9c15c5c76df28304d0eda2f7b3fc81f22cf92",
    }
    for rel, expected in digests.items():
        assert hashlib.sha256((root / rel).read_bytes()).hexdigest() == expected
