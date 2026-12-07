import numpy as np
import pytest

from r1.c3.train.kev_decision_value import outcome, score


@pytest.mark.parametrize("run,keep,expected", [
    ((1, 0), (1, 1), ("kev_only_runs", [1, 0.4, 0.3])),
    ((0, 1), (1, 1), ("baseline_only_runs", [-1, -0.4, -0.3])),
    ((0, 1), (1, 0), ("baseline_only_runs", [-1, 0.0, 0.1])),
    ((1, 1), (1, 0), ("kev_only_keeps", [0, 0.4, 0.4])),
    ((1, 1), (0, 1), ("baseline_only_keeps", [0, -0.4, -0.4])),
    ((0, 0), (1, 0), ("agree", [0, 0.0, 0.0])),
])
def test_one_step_accounting(run, keep, expected):
    direction, values = outcome(run, keep, 0.4)
    assert direction == expected[0]
    assert values == pytest.approx(expected[1])


def test_released_gain_scored_only_after_decision():
    low, high = np.eye(12)[[1, 10]].tolist()
    train = [{"proposal_id": "t", "node": "node", "y": low}]
    dev = [{"proposal_id": "d", "node": "node", "instance": "start",
            "sigma_node": 2., "sigma_cmp": 1., "delta_hat": 1.}]
    pred = [{"proposal_id": "d", "probabilities": high}]
    for gain in (-1., 1.):
        result = score(train, dev, pred, [{"proposal_id": "d", "delta_label": gain}])
        assert result["totals_by_direction"]["kev_only_runs"]["rows"] == 1
        assert result["pooled"]["estimate"] == pytest.approx([1., gain / 2., gain / 2. - 0.1])
