"""Frozen FLA configs for P.4 prediction and dev-only discovery."""
from __future__ import annotations

from contextlib import contextmanager
from importlib import import_module
import json
import os
import re

from r1.scripts.htcondor.trackp_p4 import p4_a5_kernel_sweep as sweep, p4_predict_only as pred

SCHEMA = "trackp_p4_predict_kernel_settings/v1"
SOURCE_BY_BASE = {
    "kev-4b": "A5",
    "kev-0.8b": "A5-kev-0.8b",
    "qwen3.5-0.8b-base": "A5-qwen3.5-0.8b-base",
    "qwen3.5-4b-base": "A5-qwen3.5-4b-base",
}
KINDS = {"full", "tail"}
KERNEL_NAME = re.compile(r"fla\.(?:[A-Za-z_]\w*\.)+[A-Za-z_]\w*")


def check_environment():
    if os.environ.get("TRITON_PRINT_AUTOTUNING") != "1":
        raise pred.PredictStop("set TRITON_PRINT_AUTOTUNING=1 before Python starts")
    if {"FLA_CACHE_MODE", "FLA_CONFIG_DIR", "PYTORCH_CUDA_ALLOC_CONF"} & os.environ.keys():
        raise pred.PredictStop("unset FLA cache overrides and PYTORCH_CUDA_ALLOC_CONF")


def binding(pin, logits_sha, dev_prompt_sha, reference_sha):
    grid, = pin["grid"]
    return {
        "arm": pin["freeze_arm"], "best_tree_sha256": grid["best_tree_sha256"],
        "temperature_sha256": grid["temperature_sha256"],
        "reference_logits_sha256": logits_sha, "dev_prompt_sha256": dev_prompt_sha,
        "reference_predictions_sha256": reference_sha,
    }


def checked_settings(root, source, expected):
    if not isinstance(source, dict) or set(source) != {"path", "sha256"}:
        raise pred.PredictStop("reviewed kernel config record is missing for the selected base")
    data = json.loads(pred.checked(pred.relative(root, source["path"]), source["sha256"]))
    identity = data["binding"]
    if any(identity.get(key) != value for key, value in expected.items()):
        raise pred.PredictStop("kernel settings do not bind this phase-2 source arm")
    if expected["arm"] == "A5":
        settings = sweep.load_match(data, identity)
        settings = {kind: {f"{sweep.MODULES[name]}.{name}": config for name, config in group.items()}
                    for kind, group in settings.items()}
    else:
        settings = data["settings"]
        if data.get("schema") != SCHEMA or data.get("bit_identical_rows") != data.get("n_rows"):
            raise pred.PredictStop("kernel settings lack an exact dev-logits capture")
        if type(data.get("n_rows")) is not int or data["n_rows"] <= pred.DEV_BATCH:
            raise pred.PredictStop("kernel settings lack a full development roster")
    if (not isinstance(settings, dict) or settings.keys() != KINDS
            or any(not isinstance(group, dict) or not group for group in settings.values())
            or any(not KERNEL_NAME.fullmatch(name) for group in settings.values() for name in group)):
        raise pred.PredictStop("kernel settings require full and tail FLA assignments")
    return settings, identity


class KernelBatches:
    """Capture selected configs or force the reviewed assignment before each forward."""

    def __init__(self, autotuner_type, heuristics_type, settings=None, *, load_module=import_module):
        self.autotuner_type = autotuner_type
        self.load_module = load_module
        self.heuristics_type = heuristics_type
        self.kernels = {}
        self.assignments = None
        self.observed = {kind: {} for kind in KINDS}
        if settings is not None:
            for name in settings["full"].keys() | settings["tail"].keys():
                tuner = self.resolve(name)
                if tuner.cache or hasattr(tuner, "best_config"):
                    raise pred.PredictStop(f"kernel executed before its config was pinned: {name}")
                if any(kernel.tuner is tuner for kernel in self.kernels.values()):
                    raise pred.PredictStop(f"multiple kernel names resolve to one autotuner: {name}")
                self.kernels[name] = sweep.Kernel(tuner, tuple(tuner.configs))
            self.assignments = {
                kind: {name: self.kernels[name].choose(config, exact=True) for name, config in group.items()}
                for kind, group in settings.items()
            }

    def resolve(self, name):
        return sweep.resolve_autotuner(name, self.autotuner_type, self.heuristics_type, load_module=self.load_module)

    @contextmanager
    def batch(self, size):
        kind = "full" if size == pred.DEV_BATCH else "tail"
        observed = self.observed[kind]
        if self.assignments is not None:
            assignment = self.assignments[kind]
            sweep.apply({name: self.kernels[name] for name in assignment}, assignment)
            expected = {id(self.kernels[name].tuner): (name, config) for name, config in assignment.items()}
        original = self.autotuner_type.run

        def run(tuner, *args, **kwargs):
            if self.assignments is None:
                name = f"{tuner.base_fn.__module__}.{tuner.base_fn.__name__}"
                if name not in observed and (not KERNEL_NAME.fullmatch(name) or self.resolve(name) is not tuner):
                    raise pred.PredictStop(f"unexpected autotuner in dev capture: {name}")
            else:
                if id(tuner) not in expected:
                    raise pred.PredictStop(f"unbound Triton autotuner: {tuner.base_fn.__name__}")
                name, config = expected[id(tuner)]
                if tuner.configs != [config]:
                    raise pred.PredictStop(f"Triton config changed before forward: {name}")
            result = original(tuner, *args, **kwargs)
            selected = tuner.best_config.all_kwargs()
            if self.assignments is not None and tuner.best_config is not config:
                raise pred.PredictStop(f"forward did not use the forced config for {name}")
            if observed.setdefault(name, selected) != selected:
                raise pred.PredictStop(f"{kind} development batches chose different configs for {name}")
            return result

        self.autotuner_type.run = run
        try:
            yield
        finally:
            self.autotuner_type.run = original


def check_trace(trace_path, *, capture):
    raw = trace_path.read_bytes()
    lines = sum(b"Triton autotuning for function " in line for line in raw.splitlines())
    if lines and not capture:
        raise pred.PredictStop("pinned prediction emitted a Triton autotune line")
    return {"autotune_lines": lines, "autotune_stdout_sha256": pred.sha(raw)}
