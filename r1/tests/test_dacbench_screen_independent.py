"""Independent acceptance checks for local/20261216-02 (LeadingOnes B CPU candidate).

Written without importing or copying the candidate's test helpers. Uses production
entry points only (step, draw_mask, initial, trial, fit, forecast, prediction_rows,
_write_refits, main/write_predictions refusal paths, allocation/ledger).
"""
from __future__ import annotations

import hashlib
import inspect
import io
import itertools as it
import json
import math
import random
import struct
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pytest

from r1.c3 import dacbench as db
from r1.c3 import dacbench_screen as b

REPO = Path(__file__).resolve().parents[2]
PINNED = {
    "r1/c3/dacbench.py": "1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0",
    "r1/c3/dacbench_screen.py": "07e8207b67bddb9f06c309de112252223e8a3d867d4727c4757e031bacbe5270",
    "r1/tests/test_dacbench_screen.py": "d49385dc05e302361c4b713aa97384849727c581a350ce26ed2558272c70db8d",
    "r1/tests/test_dacbench_kernels.py": "517f9eaa83d29588d128e55ac16c56c5b8492590d0ddd11dae54f3d486b9e343",
}


def test_four_candidate_file_sha256_values():
    for rel, want in PINNED.items():
        got = hashlib.sha256((REPO / rel).read_bytes()).hexdigest()
        assert got == want, f"{rel}: {got} != {want}"


def _score(task, bits):
    if task == "OM":
        return sum(bits)
    out = 0
    for bit in bits:
        if not bit:
            break
        out += 1
    return out


def _feed(values, bounds):
    it_values = iter(zip(values, bounds, strict=True))

    def draw(bound):
        x, expected = next(it_values)
        assert bound == expected
        return x

    return draw


def test_production_step_every_bitstring_and_every_nonempty_mask():
    for n in (6, 8):
        for task in ("OM", "LO"):
            bits_all = list(it.product((0, 1), repeat=n))
            for bits in bits_all:
                old = _score(task, bits)
                for radius in range(1, n + 1):
                    for mask in it.combinations(range(n), radius):
                        result = b.step(task, bits, (radius,), 0, 1, mask=mask)
                        if old == n:
                            assert result is None
                            continue
                        cand = tuple(bit ^ int(j in mask) for j, bit in enumerate(bits))
                        new = _score(task, cand)
                        assert result.initial_score == old
                        assert result.candidate_bits == cand
                        assert result.candidate_score == new
                        assert result.retained_bits == (cand if new >= old else tuple(bits))
                        assert result.retained_score == max(old, new)
    # absorption and exhaustion never consume a draw/mask
    no_draw = lambda _: pytest.fail("draw called at absorption/exhaustion")
    assert b.step("OM", (0,) * 6, (1,), 0, 0, no_draw) is None
    assert b.step("LO", (1,) * 6, (1,), 0, 2, no_draw) is None


def test_ties_absorption_and_invalid_step_inputs():
    # OM tie: equal score retains the candidate (new >= old)
    bits = (1, 1, 0, 0, 0, 0)
    tie = b.step("OM", bits, (2,), 0, 1, mask=(0, 2))
    assert tie.candidate_score == tie.initial_score == 2
    assert tie.retained_bits == (0, 1, 1, 0, 0, 0) and tie.retained_score == 2
    # LO tie: flipping positions strictly after the leading break point keeps score
    bits = (1, 1, 0, 0, 0, 0)
    tie = b.step("LO", bits, (2,), 0, 1, mask=(3, 4))
    assert tie.candidate_score == tie.initial_score == 2
    assert tie.retained_bits == (1, 1, 0, 1, 1, 0) and tie.retained_score == 2
    # invalid masks, actions and budgets fail closed
    for bad_mask in [(1, 1), (0, 6), (-1, 2), (0,), (0, 1, 2)]:
        with pytest.raises(ValueError):
            b.step("LO", bits, (2,), 0, 1, mask=bad_mask)
    for bad_action in (-1, 1, True):
        with pytest.raises(ValueError):
            b.step("LO", bits, (2,), bad_action, 1, lambda high: 0)
    with pytest.raises(ValueError):
        b.step("LO", bits, (2,), 0, -1, lambda high: 0)
    with pytest.raises(ValueError):
        b.step("LO", bits, (2,), 0, 1)  # neither mask nor draw


def test_draw_mask_bounded_fisher_yates_exhaustive_every_radius():
    for n in (6, 8):
        for radius in range(1, n + 1):
            bounds = tuple(range(n, n - radius, -1))
            counts = Counter()
            for seq in it.product(*(range(bound) for bound in bounds)):
                calls = []
                draws = _feed(seq, bounds)

                def tracked(bound):
                    calls.append(bound)
                    return draws(bound)

                got = b.draw_mask(n, radius, tracked)
                assert calls == list(bounds)
                perm = list(range(n))
                for k, offset in enumerate(seq):
                    j = k + offset
                    perm[k], perm[j] = perm[j], perm[k]
                expected = tuple(sorted(perm[:radius]))
                assert got == expected
                counts[got] += 1
            assert set(counts) == set(it.combinations(range(n), radius))
            assert set(counts.values()) == {math.factorial(radius)}
            assert sum(counts.values()) == math.prod(bounds)
    # rejecting an out-of-bound draw
    with pytest.raises(ValueError):
        b.draw_mask(8, 2, lambda high: high)


def test_initial_laws_and_replay_of_trial_streams():
    for n in (6, 8):
        for bits in it.product((0, 1), repeat=n):
            assert b.initial(n, _feed(bits, (2,) * n)) == bits
        if n == 6:
            counts = Counter(b.initial(n, _feed(bits, (2,) * n)) for bits in it.product((0, 1), repeat=n))
            assert sum(counts.values()) == 64
    # independent replay: separate suffix/offer/mask streams from the declared namespace
    def stream(seed_key):
        digest = hashlib.sha256(seed_key.encode()).digest()[:8]
        return random.Random(int.from_bytes(digest, "big") & ((1 << 63) - 1))

    for n, radii, spec in ((10, (1, 4), (10, (1, 4), 4)), (8, (2, 7), (8, (2, 7), 3))):
        for cell in range(5):
            for root in range(4):
                suffix = stream(f"dac-v11/B/screen/engineering/{cell}/{root}/0/suffix/0")
                offer = stream(f"dac-v11/B/screen/engineering/{cell}/{root}/0/offer/0")
                mask_rng = stream(f"dac-v11/B/screen/engineering/{cell}/{root}/0/mask/0")
                if spec[1] != radii:
                    continue
                bits = [1] * spec[2] + [0] + [suffix.randrange(2) for _ in range(spec[0] - spec[2] - 1)]
                chosen = radii[offer.randrange(2)]
                perm = list(range(n))
                for k in range(chosen):
                    j = k + mask_rng.randrange(n - k)
                    perm[k], perm[j] = perm[j], perm[k]
                mask = sorted(perm[:chosen])
                for j in mask:
                    bits[j] ^= 1
                expected_delta = max(0, _score("LO", tuple(bits)) - spec[2])
                assert b.trial("engineering", cell, root, 0, spec) == (spec[0], spec[2], chosen, expected_delta)
    # repeated replay is identical
    assert b.trial("engineering", 0, 0, 0, (10, (1, 4), 4)) == b.trial("engineering", 0, 0, 0, (10, (1, 4), 4))


def test_seed_allocation_count_digest_and_namespace_ledger():
    values = np.fromiter(b.allocation(), dtype=np.uint64, count=8_021_776)
    assert len(values) == 8_021_776
    raw = values.astype(">u8").tobytes()
    assert hashlib.sha256(raw).hexdigest() == "530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0"
    assert np.unique(values).size == len(values)
    assert int(values.min()) == 98293473189
    ledger = b.ledger()
    assert ledger["records"] == 8_021_776
    assert ledger["sha256"] == "530546d9c8a1838d17a18b98dc0c5b131e1d48aea52cc55e0a66e9b7df3676b0"
    assert ledger["minimum"] == 98293473189
    assert ledger["collisions"] == 0 and ledger["narrowing"] is False
    assert ledger["encoding"] == "uint64 big endian, generator order"
    assert ledger["reserved_ranges"] >= 81


def _model_from_fit():
    # one development/engineering fit only; no validation map
    cells = b.grid(b.FIT)
    return b.fit(b.trial("engineering", cell, root, 0, spec)
                 for cell, spec in enumerate(cells) for root in range(8))


def test_forecast_is_price_free_and_one_fit_serves_both_predictions():
    params = list(inspect.signature(b.forecast).parameters)
    assert params == ["model", "n", "radii", "i"]
    assert "price" not in b.forecast.__code__.co_varnames
    assert "price" not in b.forecast.__code__.co_names
    assert "paper_b_screen" not in inspect.getsource(b.forecast).lower()
    model = _model_from_fit()
    p = b.forecast(model, 10, (1, 8), 4)
    q = b.forecast(model, 10, (8, 1), 4)
    assert p["informed"] == q["informed"][::-1]
    assert p["context"] == q["context"]
    expected = [min(6, max(0.0, x)) for x in p["raw"]]
    assert p["informed"] == [format(x, ".12f") for x in expected]
    assert p["context"] == format(sum(expected) / 2, ".12f")
    # capture fit calls and forecast model identity inside _write_refits
    fitted, seen = [], []

    real_fit, real_forecast = b.fit, b.forecast

    def fit_wrapper(rows):
        model = real_fit(rows)
        fitted.append(model)
        return model

    def forecast_wrapper(model, n, radii, i):
        out = real_forecast(model, n, radii, i)
        seen.append((id(model), out["informed"], out["context"]))
        return out

    b.fit, b.forecast = fit_wrapper, forecast_wrapper
    try:
        streams = [io.BytesIO() for _ in range(3)]
        rows = b._write_refits(*streams, b.grid(b.FIT), [(10, (1, 4), 4)], 2, 4, "engineering")
    finally:
        b.fit, b.forecast = real_fit, real_forecast
    assert rows == 2 and len(fitted) == 2
    assert len(seen) == 4  # offered + mirror for each of two repeats
    by_repeat = [seen[i:i + 2] for i in range(0, 4, 2)]
    for repeat_i, entries in enumerate(by_repeat):
        assert entries[0][0] == entries[1][0]
        assert entries[0][0] in {id(m) for m in fitted}
        # both informed and context come from the same forecast return and model
        assert entries[0][1] and entries[0][2]


def test_no_validation_gain_path_in_engineering_entrypoints(monkeypatch):
    # database validation/scoring functions must not be called by engineering code
    forbidden = ("paper_b_screen", "expected_retained_increment", "solve")
    for name in forbidden:
        if hasattr(db, name):
            monkeypatch.setattr(db, name, lambda *a, _n=name: pytest.fail(f"validation path called: {_n}"))
    monkeypatch.setattr(b, "runtime", lambda: {})
    result = b.qualify()
    assert result["engineering_rows"] == 1280
    assert result["before"] == {"rank": 18, "condition": "infinity"}
    assert result["after"]["rank"] == 20
    assert "EVAL" not in inspect.getsource(b.qualify)
    # prediction_rows also only calls forecast (price-free) and no validation helper
    model = {"coefficients": [0.0] * len(b.TERMS)}
    rows = list(b.prediction_rows(0, model, [(10, (1, 4), 4)]))
    assert len(rows) == 1
    obj = json.loads(rows[0])
    assert set(obj) == {"cell", "context", "i", "informed", "n", "radii", "raw", "repeat"}


def test_cli_cannot_start_formal_fit_and_write_predictions_refusals(tmp_path, monkeypatch):
    env = {
        **__import__("os").environ,
        "VECLIB_MAXIMUM_THREADS": "1", "OMP_NUM_THREADS": "1",
        "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
    }
    for word in ("fit", "train", "write_predictions", "score", "validation"):
        proc = subprocess.run([sys.executable, "-B", "-m", "r1.c3.dacbench_screen", word],
                              cwd=REPO, env=env, capture_output=True, text=True)
        assert proc.returncode != 0
        assert "invalid choice" in proc.stderr or "usage:" in proc.stderr.lower()
    # drift refuses before creating the output directory
    monkeypatch.setattr(b, "runtime", lambda: {"pin": "r"})
    monkeypatch.setattr(b, "ledger", lambda: {"seed": "s"})
    for rt, led in (({}, {"seed": "s"}), ({"pin": "r"}, {})):
        dest = tmp_path / "never"
        with pytest.raises(ValueError):
            b.write_predictions(dest, approved_runtime=rt, approved_ledger=led)
        assert not dest.exists()
    # existing/partial directory is refused and untouched
    dest = tmp_path / "partial"
    dest.mkdir()
    sentinel = dest / "fits.jsonl"
    sentinel.write_text("partial-evidence")
    with pytest.raises(FileExistsError):
        b.write_predictions(dest, approved_runtime={"pin": "r"}, approved_ledger={"seed": "s"})
    assert sentinel.read_text() == "partial-evidence"
    assert not (dest / "prediction-receipt.json").exists()
    # an exception during writing preserves the partial attempt and a second attempt refuses
    dest2 = tmp_path / "fresh"

    def broken_refits(fits, predictions, raw, *args, **kwargs):
        fits.write(b"partial-fit-row\n")
        predictions.write(b"partial-prediction-row\n")
        raw.write(b"partial-training-row\n")
        raise RuntimeError("injected partial failure")

    monkeypatch.setattr(b, "_write_refits", broken_refits)
    with pytest.raises(RuntimeError):
        b.write_predictions(dest2, approved_runtime={"pin": "r"}, approved_ledger={"seed": "s"})
    assert (dest2 / "fits.jsonl").read_bytes() == b"partial-fit-row\n"
    assert (dest2 / "screen.jsonl").read_bytes() == b"partial-prediction-row\n"
    assert not (dest2 / "prediction-receipt.json").exists()
    with pytest.raises(FileExistsError):
        b.write_predictions(dest2, approved_runtime={"pin": "r"}, approved_ledger={"seed": "s"})
