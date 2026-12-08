"""Synthetic-only tests for the A5 dev logits diagnostic."""
import hashlib
from unittest.mock import Mock

import numpy as np
import pytest

from r1.scripts.htcondor.trackp_p4 import p4_a5_replay_probe as probe


def test_sealed_dev_logits_require_exact_selected_file(tmp_path):
    run_dir = "selected/attempt-02"
    selected = f"{run_dir}/stage_s/pred_val_logits.npy"
    path = tmp_path / selected
    path.parent.mkdir(parents=True)
    values = np.zeros((2, 12), dtype=np.float32)
    np.save(path, values, allow_pickle=False)
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    pin = {"grid": [{"run_dir": run_dir}]}
    seal = f"{sha}  {selected}\n".encode()
    got, digest = probe.sealed_logits(pin, seal, phase2_root=tmp_path)
    assert np.array_equal(got, values) and digest == sha
    with pytest.raises(probe.pred.PredictStop, match="duplicate"):
        probe.sealed_logits(pin, seal * 2, phase2_root=tmp_path)
    with pytest.raises(probe.pred.PredictStop, match="absent"):
        probe.sealed_logits(pin, b"", phase2_root=tmp_path)
    path.write_bytes(b"tampered")
    with pytest.raises(probe.pred.PredictStop, match="SHA-256 differs"):
        probe.sealed_logits(pin, seal, phase2_root=tmp_path)


def test_compare_logits_checks_bitwise_rows_and_full_batch_boundaries():
    reference = np.zeros((33, 12), dtype=np.float32)
    candidate = reference.copy()
    candidate[15, 0] = 0.125
    candidate[16, 0] = -0.5
    candidate[32, 0] = -0.0
    assert probe.summarize_logits(candidate, reference, 33) == {
        "max_abs_logit_error": 0.5,
        "bit_identical_rows": 30,
        "per_batch_max_abs_logit_error": [0.125, 0.5, 0.0],
    }
    with pytest.raises(probe.pred.PredictStop, match="float32"):
        probe.summarize_logits(candidate.astype(np.float64), reference, 33)


@pytest.mark.parametrize("base,checkpointed", [
    ("kev-4b", True), ("qwen3.5-4b-base", True),
    ("kev-0.8b", False), ("qwen3.5-0.8b-base", False),
])
def test_phase2_preamble_carries_fit_flags_and_dev_order(base, checkpointed):
    model = Mock()
    prompts = [object(), object()]
    forward = Mock()

    def check_warmup(*args, **kwargs):
        assert model.enable_gradient_checkpointing.called is checkpointed
        model.train.assert_not_called()

    forward.side_effect = check_warmup
    probe.phase2_preamble(model, base, prompts, forward=forward)
    forward.assert_called_once_with(model, prompts, batch_size=16)
    model.train.assert_called_once_with()
