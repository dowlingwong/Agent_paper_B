import json
import math
from types import SimpleNamespace

import pytest

from r1.c3 import b4f_refit as ref
from r1.c3.b4f_executor import _B4FLimitedPrior
from r1.c3.train.metrics import mean_rps

HOT = [1.] + [0.] * 11
FLAT = [1. / 12] * 12


def test_temperature():
    assert ref.fit_temperature([FLAT], [FLAT]) == .05
    # Two logit levels. CE derivative in inverse T is p0 - y0.
    # A small gap avoids saturation at the lower endpoint.
    x = [.1] + [0.] * 11
    assert ref.fit_temperature([x], [HOT]) == .05
    assert ref.fit_temperature([x], [FLAT]) == 20.
    # exp(2/T) = 11 y0 / (1-y0) for y0=1/2.
    t = ref.fit_temperature([[2.] + [0.] * 11], [[.5] + [1/22] * 11])
    assert abs(t - 2/math.log(11)) < 1e-7
    assert ref.fit_temperature([[1e4] * 12], [HOT]) == .05


@pytest.mark.parametrize("bad", [[], HOT[:-1], [True] + HOT[1:],
                                 [math.nan] + HOT[1:], [math.inf] + HOT[1:]])
def test_bad_row(bad):
    with pytest.raises(ValueError):
        ref.fit_temperature([bad], [HOT])
    with pytest.raises(ValueError):
        ref.fit_temperature([HOT], [bad])


def test_nonfinite_objective():
    with pytest.raises(ValueError):
        ref.fit_temperature([[1e308, -1e308] + [0.] * 10], [FLAT])


def test_wire():
    p = ref.server_probs(HOT, 2.)
    assert p[0] / p[1] == pytest.approx(math.exp(.5))
    response = SimpleNamespace(probs=tuple(json.loads(json.dumps(p))))
    calls = []
    prior = _B4FLimitedPrior(SimpleNamespace(forecast=lambda: response),
                             SimpleNamespace(sidecar_forecast=lambda: calls.append(1)))
    assert ref.dispatch(prior).probs == p
    response.probs = [1 + 9e-13] + HOT[1:]
    assert ref.dispatch(prior) is response
    for bad in ([1 + 2e-12] + HOT[1:], [1., -1e-14] + HOT[2:], [math.nan] * 12):
        response.probs = bad
        with pytest.raises(ValueError):
            ref.dispatch(prior)
    assert len(calls) == 5


def test_freeze():
    assert ref.schedule(1) == (1, 1, (0, 1, 2, 3, 4, 5))
    assert ref.schedule(65)[:2] == (5, 2)
    assert ref.schedule(65)[2][:5] == (0, 2, 3, 4, 5)
    assert ref.select_checkpoint(enumerate([.3, .3, .3, .2])) == 0
    assert ref.select_checkpoint(enumerate([.3, math.nextafter(.3, 0), .3])) == 1
    for p, y in [(HOT, FLAT), (FLAT, HOT), (FLAT, FLAT), (HOT[::-1], HOT[1:]+[1.])]:
        assert ref.validation_rps([p], [y]) == pytest.approx(mean_rps([p], [y]), abs=1e-15)


def test_partial_batch():
    assert list(ref.microbatches(27)) == [
        ((0, 8, .5), (8, 16, .5)), ((16, 24, 8/11), (24, 27, 3/11))]
    assert list(ref.microbatches(1)) == [((0, 1, 1.),)]


def test_fit_settings():
    torch = SimpleNamespace(
        manual_seed=lambda seed: setattr(torch, "seed", seed), float32="float32",
        set_default_dtype=lambda dtype: setattr(torch, "dtype", dtype),
        use_deterministic_algorithms=lambda flag: setattr(torch, "deterministic", flag),
        backends=SimpleNamespace(cudnn=SimpleNamespace(),
                                 cuda=SimpleNamespace(matmul=SimpleNamespace())))
    import random
    import numpy as np
    state = random.getstate(), np.random.get_state()
    try:
        ref.initialize_fit(torch)
        assert torch.seed == 0 and torch.dtype == "float32" and torch.deterministic
        assert torch.backends.cudnn.deterministic and not torch.backends.cudnn.benchmark
        assert not torch.backends.cudnn.allow_tf32
        assert not torch.backends.cuda.matmul.allow_tf32
    finally:
        random.setstate(state[0])
        np.random.set_state(state[1])
