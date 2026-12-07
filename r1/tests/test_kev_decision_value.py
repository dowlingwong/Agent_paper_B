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


LOW, HIGH = np.eye(12)[[1, 10]].tolist()


def dev_row(pid, node="node"):
    return {"proposal_id": pid, "node": node, "instance": f"{node}-start",
            "sigma_node": 2., "sigma_cmp": 1., "delta_hat": 1.}


def audit_row(pid, gain, seeds=5):
    return {"proposal_id": pid, "delta_label": gain, "soft_parameters": {"k_label": seeds}}


@pytest.mark.parametrize("gain", [-60., 60.])
def test_released_gain_scored_only_after_decision(gain):
    train = [{"proposal_id": "t", "node": "node", "y": LOW}]
    dev = [dev_row("d")]
    pred = [{"proposal_id": "d", "probabilities": HIGH}]
    result = score(train, dev, pred, [audit_row("d", gain)])
    assert result["totals_by_direction"]["kev_only_runs"]["rows"] == 1
    assert result["pooled"]["estimate"] == pytest.approx([1., gain / 2., gain / 2. - 0.1])


def test_agreements_enter_bootstrap_and_tasks_can_have_different_weights():
    train = [{"proposal_id": "t1", "node": "node", "y": HIGH},
             {"proposal_id": "t2", "node": "other", "y": HIGH}]
    dev = [dev_row("d1"), dev_row("d2"), dev_row("d3", "other")]
    pred = [{"proposal_id": pid, "probabilities": probs}
            for pid, probs in (("d1", LOW), ("d2", HIGH), ("d3", HIGH))]
    result = score(train, dev, pred, [audit_row("d1", 1.), audit_row("d2", 1., 4), audit_row("d3", 1.)])
    assert result["both_run_rows"] == 2
    assert result["partial_label_rows"] == 1
    assert result["paired_means_by_task"]["node"]["rows"] == 2
    assert result["pooled"]["estimate"] == pytest.approx([-1 / 3, -0.5 / 3, -0.4 / 3])
    assert result["equal_task"]["estimate"] == pytest.approx([-0.25, -0.125, -0.1])


def test_zero_noise_refuses_before_decision_or_normalization():
    train = [{"proposal_id": "t", "node": "node", "y": LOW}]
    dev = [dev_row("d") | {"sigma_node": 0.}]
    pred = [{"proposal_id": "d", "probabilities": HIGH}]
    with pytest.raises(ValueError, match="invalid noise scale"):
        score(train, dev, pred, [audit_row("d", 1.)])
