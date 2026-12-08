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


@pytest.mark.parametrize(("devices", "foreign", "message"), [
    (["leased"], 0, None),
    (["leased", "other"], 0, "leased card only"),
    ([], 0, "leased card only"),
    (["leased"], 1, "foreign process"),
])
def test_gpu_check_requires_one_card_and_excludes_foreign_compute(monkeypatch, devices, foreign, message):
    from r1.c3.d3 import endpoint_guard
    from r1.c3.train import run

    check = Mock()
    monkeypatch.setattr(run, "_check_cuda_card", check)
    monkeypatch.setattr(run, "foreign_compute_processes", lambda uuid: {"count": foreign})
    apps = [{"pid": 42, "gpu_uuid": card} for card in devices] + [{"pid": 43, "gpu_uuid": "other"}]
    monkeypatch.setattr(endpoint_guard.HostProbe, "compute_apps", lambda self: apps)
    monkeypatch.setattr(probe.os, "getpid", lambda: 42)
    if message:
        with pytest.raises(probe.pred.PredictStop, match=message):
            probe.gpu_check("leased")
    else:
        assert probe.gpu_check("leased") == {"pid": 42, "gpu_uuid": "leased"}
    check.assert_called_once_with("leased")


@pytest.mark.parametrize(("overrides", "leg", "message"), [
    ({}, "fresh", None),
    ({probe.ALLOCATOR: probe.PHASE2_ALLOCATOR}, "phase2-path", None),
    ({"TRITON_PRINT_AUTOTUNING": "0"}, "fresh", "TRITON_PRINT_AUTOTUNING"),
    ({"CUDA_VISIBLE_DEVICES": "0,5"}, "fresh", "one Ada GPU UUID"),
    ({"HF_HUB_OFFLINE": "0"}, "fresh", "pinned offline cache"),
    ({}, "phase2-path", "allocator environment"),
    ({probe.ALLOCATOR: probe.PHASE2_ALLOCATOR}, "fresh", "allocator environment"),
])
def test_probe_environment(monkeypatch, tmp_path, overrides, leg, message):
    from types import SimpleNamespace

    gpu = "GPU-12345678-1234-1234-1234-123456789abc"
    args = SimpleNamespace(assets=tmp_path / "assets", harness=tmp_path / "harness", leg=leg)
    env = {"TRITON_PRINT_AUTOTUNING": "1", "CUDA_VISIBLE_DEVICES": gpu,
           "AR_HARNESS_ROOT": str(args.harness), "HF_HOME": str(args.assets / "hf"),
           "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1"}
    monkeypatch.delenv(probe.ALLOCATOR, raising=False)
    for key, value in (env | overrides).items():
        monkeypatch.setenv(key, value)
    if message:
        with pytest.raises(probe.pred.PredictStop, match=message):
            probe.check_environment(args)
    else:
        assert probe.check_environment(args) == (args.assets, args.harness, gpu, overrides.get(probe.ALLOCATOR))


@pytest.mark.parametrize(("isolated", "bytecode", "pins", "message"), [
    (0, True, [], "-IB"),
    (1, False, [], "-IB"),
    (1, True, ["--kernel-pins", "configs.json"], "config SHA-256"),
    (1, True, ["--kernel-pins-sha256", "a" * 64], "config SHA-256"),
])
def test_cli_refuses_unisolated_or_unbound_runs(monkeypatch, capsys, isolated, bytecode, pins, message):
    from types import SimpleNamespace

    monkeypatch.setattr(probe, "sys", SimpleNamespace(flags=SimpleNamespace(isolated=isolated),
                                                       dont_write_bytecode=bytecode, stderr=probe.sys.stderr))
    execute = Mock()
    monkeypatch.setattr(probe, "execute", execute)
    assert probe.main(["--arm", "A5", "--leg", "fresh", "--leg-id", "unit",
                       "--dev-prompts-sha256", "a" * 64, "--assets", "assets", "--harness", "harness", *pins]) == 2
    assert message in capsys.readouterr().err
    execute.assert_not_called()


def test_kernel_pins_are_exact_and_applied_before_first_use():
    from types import SimpleNamespace

    class Autotuner:
        def __init__(self):
            self.cache = {}
            self.configs = [SimpleNamespace(all_kwargs=lambda: {"num_warps": 4}),
                            SimpleNamespace(all_kwargs=lambda: {"num_warps": 8})]

    norm, kkt = Autotuner(), Autotuner()
    module = SimpleNamespace(l2norm_fwd_kernel=norm, chunk_gated_delta_rule_fwd_kkt_solve_kernel=kkt)
    kwargs = {"autotuner_type": Autotuner, "load_module": lambda _: module}
    first = "fla.ops.l2norm_fwd_kernel"
    second = "fla.ops.chunk_gated_delta_rule_fwd_kkt_solve_kernel"
    with pytest.raises(probe.pred.PredictStop, match="exactly one"):
        probe.pin_kernel_configs({first: {"num_warps": 4}, second: {"num_warps": 16}}, **kwargs)
    assert len(norm.configs) == 2
    probe.pin_kernel_configs({first: {"num_warps": 4}, second: {"num_warps": 8}}, **kwargs)
    assert [config.all_kwargs() for config in norm.configs] == [{"num_warps": 4}]
    assert [config.all_kwargs() for config in kkt.configs] == [{"num_warps": 8}]
    norm.cache["used"] = norm.configs[0]
    with pytest.raises(probe.pred.PredictStop, match="unused"):
        probe.pin_kernel_configs({first: {"num_warps": 4}}, **kwargs)
