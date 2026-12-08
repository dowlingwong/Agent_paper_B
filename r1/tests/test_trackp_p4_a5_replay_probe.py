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
    ({"FLA_CACHE_MODE": "default"}, "fresh", "unset FLA_CACHE_MODE"),
    ({"FLA_CONFIG_DIR": "/configs"}, "fresh", "unset FLA_CACHE_MODE"),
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
    for key in (probe.ALLOCATOR, "FLA_CACHE_MODE", "FLA_CONFIG_DIR"):
        monkeypatch.delenv(key, raising=False)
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


def test_batch_selection_keeps_original_boundaries():
    assert probe.batch_slices("0,23", 371) == [slice(0, 16), slice(368, 371)]
    assert len(probe.batch_slices(None, 371)) == 24
    for bad in ("24", "0,0", "23,0", "-1", "0,"):
        with pytest.raises(probe.pred.PredictStop, match="batch"):
            probe.batch_slices(bad, 371)


def test_sealed_reference_digest_is_checked_before_opening_member(monkeypatch, tmp_path):
    sha = "a" * 64
    pin = {"grid": [{"run_dir": "selected/attempt-02"}]}
    seal = f"{sha}  selected/attempt-02/stage_s/pred_val_logits.npy\n".encode()
    verify = Mock()
    monkeypatch.setattr(probe.pred, "checked", verify)
    with pytest.raises(probe.pred.PredictStop, match="reference logits SHA-256"):
        probe.sealed_logits(pin, seal, phase2_root=tmp_path, expected="b" * 64)
    verify.assert_not_called()


@pytest.mark.parametrize(("flags", "message"), [
    (["--sweep", "one-at-a-time,pairs", "--batches", "0"], "sealed reference"),
    (["--sweep", "one-at-a-time,pairs", "--batches", "1",
      "--reference-logits-sha256", "a" * 64], "batch 0 only"),
    (["--pin", "match.json", "--reference-logits-sha256", "a" * 64], "two passes"),
    (["--reference-logits-sha256", "abc"], "sealed dev logits SHA-256"),
    (["--discover-only", "--batches", "0", "--reference-logits-sha256", "a" * 64], "without a scoring pass"),
])
def test_sweep_and_pin_reject_unbound_or_wrong_rosters(monkeypatch, capsys, flags, message):
    from types import SimpleNamespace

    monkeypatch.setattr(probe, "sys", SimpleNamespace(flags=SimpleNamespace(isolated=1),
                                                       dont_write_bytecode=True, stderr=probe.sys.stderr))
    execute = Mock()
    monkeypatch.setattr(probe, "execute", execute)
    assert probe.main(["--arm", "A5", "--leg", "fresh", "--leg-id", "unit",
                       "--dev-prompts-sha256", "a" * 64, "--assets", "assets", "--harness", "harness", *flags]) == 2
    assert message in capsys.readouterr().err
    execute.assert_not_called()


def test_reference_bound_sweep_searches_singles_then_pairs_and_pins_tail(monkeypatch):
    from types import SimpleNamespace
    from r1.scripts.htcondor.trackp_p4 import p4_a5_kernel_sweep as sweep

    base = {"num_warps": 4}
    alternate = {"num_warps": 8}
    names = ("l2norm_fwd_kernel", "chunk_local_cumsum_scalar_kernel")
    monkeypatch.setattr(sweep, "FULL", dict.fromkeys(names, base))
    monkeypatch.setattr(sweep, "TAIL", dict.fromkeys(names, alternate))
    configs = tuple(SimpleNamespace(all_kwargs=lambda value=value: value) for value in (base, alternate))
    kernels = {name: sweep.Kernel(SimpleNamespace(cache={"old": object()}), configs) for name in names}
    trials = []

    def score(assignment):
        sweep.apply(kernels, assignment)
        for name, kernel in kernels.items():
            assert not kernel.tuner.cache
            assert kernel.tuner.configs == [assignment[name]]
            kernel.tuner.best_config = assignment[name]
        sweep.check_used(kernels, assignment)
        changed = sum(config is configs[1] for config in assignment.values())
        logits = np.full((16, 12), changed, dtype=np.float32)
        metrics = probe.summarize_logits(logits, np.full_like(logits, 2), 16)
        return logits, metrics

    result = sweep.tune(kernels, score, on_trial=lambda settings, _: trials.append(settings))
    assert [len(settings) for settings in trials] == [0, 1, 1, 2]
    assert result == {"full": dict.fromkeys(names, alternate), "tail": dict.fromkeys(names, alternate)}
    payload = {"schema": sweep.SCHEMA, "binding": {"ref": "a"}, "match": result,
               "tested_batch": 0, "exact_rows": 16}
    assert sweep.load_match(payload, {"ref": "a"}) == result
    with pytest.raises(probe.pred.PredictStop, match="exact A5 dev reference"):
        sweep.load_match(payload, {"ref": "b"})
    with pytest.raises(probe.pred.PredictStop, match="usable config assignment"):
        sweep.load_match({**payload, "match": None}, {"ref": "a"})


def test_observe_tuning_keys_does_not_change_forward_arguments():
    from r1.scripts.htcondor.trackp_p4 import p4_a5_kernel_sweep as sweep

    class Tuner:
        arg_names = ("x", "NB")
        keys = ("NB",)

        def run(self, x, *, NB):
            return x, NB

    tuner = Tuner()
    kernel = sweep.Kernel(tuner, ())
    data = np.zeros(2, dtype=np.float32)
    with sweep.observe_keys({"kernel": kernel}) as seen:
        assert tuner.run(data, NB=2)[1] == 2
        assert seen == {"kernel": {'[2, "float32"]'}}
    assert "run" not in vars(tuner)


def test_discovery_uses_full_module_paths_and_unwraps_heuristics(monkeypatch):
    from types import SimpleNamespace
    from r1.scripts.htcondor.trackp_p4 import p4_a5_kernel_sweep as sweep

    class Autotuner:
        def __init__(self):
            self.cache = {}
            self.configs = [SimpleNamespace(all_kwargs=lambda: {"num_warps": 4}),
                            SimpleNamespace(all_kwargs=lambda: {"num_warps": 8})]

    class Heuristics:
        def __init__(self, fn):
            self.fn = fn

    exact, decoy = Autotuner(), Autotuner()
    name = "recompute_w_u_fwd_kernel"
    chosen = "fla.ops.gated_delta_rule.wy_fast"
    other = "fla.ops.delta_rule.wy_fast"
    modules = {chosen: SimpleNamespace(**{name: Heuristics(Heuristics(exact))}),
               other: SimpleNamespace(**{name: decoy})}
    monkeypatch.setattr(sweep, "MODULES", {name: chosen})
    load = Mock(side_effect=modules.__getitem__)
    found = sweep.discover(Autotuner, Heuristics, load_module=load)
    assert found[name].tuner is exact
    load.assert_called_once_with(chosen)
    pins = {f"{chosen}.{name}": {"num_warps": 8}}
    probe.pin_kernel_configs(pins, autotuner_type=Autotuner, heuristics_type=Heuristics, load_module=load)
    assert exact.configs[0].all_kwargs() == {"num_warps": 8}
    assert len(exact.configs) == 1 and len(decoy.configs) == 2

    wrapper = Heuristics(None)
    modules[chosen] = SimpleNamespace(**{name: wrapper})
    with pytest.raises(probe.pred.PredictStop, match="expected a Triton autotuner"):
        sweep.discover(Autotuner, Heuristics, load_module=load)
    wrapper.fn = wrapper
    with pytest.raises(probe.pred.PredictStop, match="cyclic"):
        sweep.discover(Autotuner, Heuristics, load_module=load)


def test_pinned_replay_reports_and_detects_unpinned_autotune():
    log = ("Triton autotuning for function l2norm_fwd_kernel finished after ...\n"
           "unrelated stdout\n"
           "Triton autotuning for function another_kernel finished after ...\n")
    assert probe.autotune_counts(log) == {"autotune_lines": 2, "unpinned_autotuners": ["another_kernel"]}
