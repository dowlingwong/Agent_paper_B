"""Engineering and development fixtures only. No validation labels, fits or maps."""
from collections import Counter, defaultdict
from fractions import Fraction as F
import hashlib
import io
import itertools as it
import json
import math
import random

import numpy as np
import pytest

from r1.c3 import dacbench as db, dacbench_screen as b


def feed(values, bounds):
    draws = iter(zip(values, bounds, strict=True))
    def take(bound):
        x, expected = next(draws)
        assert bound == expected
        return x
    return take


@pytest.mark.parametrize("n", [6, 8])
def test_all_sampler_draws(n):
    for radius in range(1, n+1):
        bounds = tuple(range(n, n-radius, -1))
        counts = Counter(b.draw_mask(n, radius, feed(seq, bounds))
                         for seq in it.product(*(range(s) for s in bounds)))
        assert set(counts) == set(it.combinations(range(n), radius))
        assert set(counts.values()) == {math.factorial(radius)}
        assert sum(counts.values()) == math.perm(n, radius)


def score(task, bits):
    return sum(bits) if task == "OM" else next((j for j, v in enumerate(bits) if not v), len(bits))


@pytest.mark.parametrize("n", [6, 8])
@pytest.mark.parametrize("task", ["OM", "LO"])
def test_all_strings_injected_masks_and_initial_laws(n, task):
    radii = tuple(reversed(range(1, n+1)))
    counts = defaultdict(Counter)
    initials = Counter()
    for bits in it.product((0, 1), repeat=n):
        assert b.initial(n, feed(bits, (2,)*n)) == bits
        old = score(task, bits)
        initials[old] += 1
        if task == "LO":
            suffix = bits[old+1:]
            assert b.initial(n, feed(suffix, (2,)*len(suffix)), old) == bits
        for action, radius in enumerate(radii):
            for mask in it.combinations(range(n), radius):
                result = b.step(task, bits, radii, action, 1, mask=mask)
                if old == n:
                    assert result is None
                    counts[old, radius][n] += 1
                    continue
                new = tuple(bit ^ int(j in mask) for j, bit in enumerate(bits))
                value = score(task, new)
                assert result.candidate_bits == new and result.candidate_score == value
                assert result.retained_bits == (new if value >= old else bits)
                assert result.initial_score == old and result.retained_score == max(old, value)
                counts[old, radius][result.retained_score] += 1
    assert {i: F(v, 2**n) for i, v in initials.items()} == db.initial_score_distribution(task, n)
    for (i, radius), row in counts.items():
        law = {j: F(c, sum(row.values())) for j, c in row.items()}
        assert law == db.transition(task, n, i, radius)
        assert sum(law.values()) == 1 and all(i <= j <= n and p > 0 for j, p in law.items())


def test_exhaustion_absorption_indices_and_ties():
    bits = (1, 0, 0, 0, 0, 0)
    no_draw = lambda _: pytest.fail("unexpected call")
    assert b.step("OM", bits, (1,), 0, 0, no_draw) is None
    assert b.step("LO", (1,)*6, (1,), 0, 2, no_draw) is None
    assert b.step("OM", bits, (2,), 0, 1, mask=(0, 1)).retained_bits == (0, 1, 0, 0, 0, 0)
    assert b.step("LO", (1,)*5+(0,), (2, 1), 1, 1, mask=(5,)).retained_score == 6
    for a in [-1, 1, True]:
        with pytest.raises(ValueError):
            b.step("LO", bits, (2,), a, 1, no_draw)
    for mask in [(1, 1), (0, 6), (0,), (-1, 2)]:
        with pytest.raises(ValueError):
            b.step("LO", bits, (2,), 0, 1, mask=mask)
    with pytest.raises(ValueError):
        b.draw_mask(8, 2, lambda high: high)


def test_separate_rng_and_replay():
    for k in range(30):
        def rng(stream):
            name = f"dac-v11/B/screen/engineering/4/{k}/0/{stream}/0"
            seed = int(hashlib.sha256(name.encode()).hexdigest()[:16], 16) % (1 << 63)
            return random.Random(seed)
        suffix = rng("suffix")
        bits = [1]*4 + [0] + [suffix.randrange(2) for _ in range(5)]
        r = (1, 4)[rng("offer").randrange(2)]
        choices = list(range(10))
        rand = rng("mask")
        for j in range(r):
            idx = rand.randrange(j, 10)
            choices[idx], choices[j] = choices[j], choices[idx]
            bits[choices[j]] ^= 1
        assert b.trial("engineering", 4, k, 0, (10, (1, 4), 4)) == (10, 4, r, max(0, score("LO", bits)-4))


def test_development_only_fit_and_predictions(monkeypatch):
    for method in ("transition", "expected_retained_increment", "paper_b_screen", "solve"):
        monkeypatch.setattr(db, method, lambda *a: pytest.fail("oracle in prediction path"))
    streams = [io.BytesIO() for _ in range(3)]
    training = b.grid(b.FIT)
    assert b._write_refits(*streams, training, [(10, (1, 4), 4)], 2, 4, "engineering") == 2
    for fit in streams[0].getvalue().splitlines():
        model = json.loads(fit)
        assert model["before"] == {"rank": 18, "condition": "infinity"}
        assert model["after"]["rank"] == 20
    assert len(streams[2].getvalue().splitlines()) == 1280
    for row in streams[1].getvalue().splitlines():
        r = json.loads(row)
        assert set(r) == {"cell", "repeat", "raw", "informed", "context", "n", "radii", "i"}
        assert r["context"] == format(sum(min(6, max(0, x)) for x in r["raw"])/2, ".12f")


def test_clip_before_mean_and_permutation():
    coef = [0.0]*20
    coef[0], coef[3] = -4, 20
    m = {"coefficients": coef}
    p = b.forecast(m, 10, (1, 8), 4)
    q = b.forecast(m, 10, (8, 1), 4)
    assert p["informed"] == ["0.000000000000", "6.000000000000"]
    assert p["context"] == q["context"] == "3.000000000000"
    assert q["informed"] == p["informed"][::-1]


def test_ledger_collision_and_half_open_endpoints():
    values = lambda seq: np.array(seq, dtype=">u8")
    b.check_seeds(values([4, 20]), [(5, 20)])
    for seq in ([5], [19], [4, 4], []):
        with pytest.raises(ValueError):
            b.check_seeds(values(seq), [(5, 20)])
    assert len(b.exclusions()) >= 81


def test_runtime_or_digest_change_cannot_create_output(monkeypatch, tmp_path):
    monkeypatch.setattr(b, "runtime", lambda: {"pin": 1})
    monkeypatch.setattr(b, "ledger", lambda: {"seed": 1})
    dest = tmp_path / "never"
    for rt, led in [({}, {"seed": 1}), ({"pin": 1}, {})]:
        with pytest.raises(ValueError):
            b.write_predictions(dest, approved_runtime=rt, approved_ledger=led)
        assert not dest.exists()


def test_host_preflight_refuses_missing_or_negative_reservations():
    for value in (None, -1, True):
        with pytest.raises(ValueError, match="outstanding"):
            b.host_packet(value)


def test_wrong_draw_and_empty_budget():
    with pytest.raises(ValueError):
        b.initial(8, lambda _: 2)
    with pytest.raises(ValueError):
        b.step("OM", (0, 0), (1,), 0, -1, lambda _: 0)


def test_no_overwrite_on_repeated_attempt(tmp_path, monkeypatch):
    monkeypatch.setattr(b, "runtime", lambda: {})
    monkeypatch.setattr(b, "ledger", lambda: {})
    sentinel = tmp_path / "existing"
    sentinel.write_text("unchanged")
    with pytest.raises(FileExistsError):
        b.write_predictions(tmp_path, approved_runtime={}, approved_ledger={})
    assert sentinel.read_text() == "unchanged"


def test_dgelsd_ridge_equals_independent_normal_equations_on_development():
    rows = [b.trial("engineering", j, k, 0, spec) for j, spec in enumerate(b.grid(b.FIT)) for k in range(3)]
    result = b.fit(rows)
    design = np.array([b.features(n, i, r) for n, i, r, _ in rows])
    y = np.array([y for _, _, _, y in rows])
    reference = np.linalg.solve(design.T @ design + len(rows)*1e-6*np.diag([0]+[1]*19), design.T @ y)
    assert np.allclose(reference, result["coefficients"], atol=1e-7, rtol=1e-7)
