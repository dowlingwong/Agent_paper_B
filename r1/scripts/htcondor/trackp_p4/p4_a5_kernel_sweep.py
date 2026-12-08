"""A5 batch-0 kernel sweep and exact-match receipt, for development probes."""
from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from itertools import combinations, product
import json
import sys

from r1.scripts.htcondor.trackp_p4 import p4_predict_only as pred

# Observed in the fresh-a and fresh-b receipts at e378544d. The latter is
# the tail-batch control. Resolve these selectors against the installed
# autotuners so the receipt carries every launch parameter.
FULL = {
    "l2norm_fwd_kernel": {"BT": 8, "num_warps": 16, "num_stages": 2},
    "chunk_local_cumsum_scalar_kernel": {"num_warps": 4, "num_stages": 2},
    "chunk_gated_delta_rule_fwd_kkt_solve_kernel": {"BK": 64, "num_warps": 1, "num_stages": 2},
    "recompute_w_u_fwd_kernel": {"num_warps": 2, "num_stages": 4},
    "chunk_gated_delta_rule_fwd_kernel_h_blockdim64": {"BV": 32, "num_warps": 4, "num_stages": 1},
    "chunk_fwd_kernel_o": {"BK": 128, "BV": 128, "num_warps": 8, "num_stages": 3},
}
TAIL = {
    **FULL,
    "l2norm_fwd_kernel": {"BT": 8, "num_warps": 4, "num_stages": 2},
    "chunk_local_cumsum_scalar_kernel": {"num_warps": 2, "num_stages": 2},
    "recompute_w_u_fwd_kernel": {"num_warps": 2, "num_stages": 3},
}
SCHEMA = "trackp_p4_a5_kernel_sweep/v1"


@dataclass(frozen=True)
class Kernel:
    tuner: object
    configs: tuple

    def choose(self, selector, *, exact=False):
        if not isinstance(selector, dict):
            raise pred.PredictStop("invalid Triton config object")
        candidates = []
        for config in self.configs:
            launch = config.all_kwargs()
            if launch == selector or (not exact and all(launch.get(k) == v for k, v in selector.items())):
                candidates.append(config)
        if len(candidates) != 1:
            raise pred.PredictStop(f"no unique declared Triton config for {selector}")
        return candidates[0]


def discover(autotuner_type):
    """Use loaded FLA exports and stop on missing or ambiguous kernels."""
    found = {name: {} for name in FULL}
    for path, module in tuple(sys.modules.items()):
        if not path.startswith("fla.") or module is None:
            continue
        attributes = vars(module)
        for name, tuners in found.items():
            value = attributes.get(name)
            if isinstance(value, autotuner_type):
                tuners[id(value)] = value
    if missing := [name for name, tuners in found.items() if len(tuners) != 1]:
        raise pred.PredictStop(f"cannot identify one loaded autotuner for each kernel: {missing}")
    return {name: Kernel(tuner, tuple(tuner.configs))
            for name, tuners in found.items() for tuner in tuners.values()}


def resolve(kernels, settings, *, exact=False):
    if not isinstance(settings, dict) or settings.keys() != kernels.keys():
        raise pred.PredictStop("kernel assignment does not cover the expected FLA kernels")
    return {name: kernel.choose(settings[name], exact=exact) for name, kernel in kernels.items()}


def apply(kernels, assignment):
    for name, kernel in kernels.items():
        kernel.tuner.configs = [assignment[name]]
        kernel.tuner.cache.clear()
        if hasattr(kernel.tuner, "best_config"):
            del kernel.tuner.best_config


def check_used(kernels, assignment):
    for name, kernel in kernels.items():
        selected = getattr(kernel.tuner, "best_config", None)
        if selected is None or selected.all_kwargs() != assignment[name].all_kwargs():
            raise pred.PredictStop(f"forward did not use the forced config for {name}")


def serialize(assignment):
    return {name: config.all_kwargs() for name, config in assignment.items()}


@contextmanager
def observe_keys(kernels):
    """Capture Triton 3.2 tuning keys even when tuning is bypassed."""
    seen = {name: set() for name in kernels}
    original = {name: vars(kernel.tuner).get("run") for name, kernel in kernels.items()}

    def observe(name, tuner, run):
        def recorded(*args, **kwargs):
            ordered = dict(zip(tuner.arg_names, args)) | kwargs
            relevant = {key: value for key, value in ordered.items() if key in tuner.arg_names}
            values = [relevant[key] for key in tuner.keys if key in relevant]
            values.extend(str(value.dtype) for value in relevant.values() if hasattr(value, "dtype"))
            seen[name].add(json.dumps(values, default=str))
            return run(*args, **kwargs)
        return recorded

    try:
        for name, kernel in kernels.items():
            kernel.tuner.run = observe(name, kernel.tuner, kernel.tuner.run)
        yield seen
    finally:
        for name, kernel in kernels.items():
            if original[name] is None:
                del kernel.tuner.run
            else:
                kernel.tuner.run = original[name]


def load_match(value, identity):
    if (not isinstance(value, dict) or value.get("schema") != SCHEMA or value.get("binding") != identity
            or value.get("tested_batch") != 0 or value.get("exact_rows") != pred.DEV_BATCH):
        raise pred.PredictStop("matching sweep receipt does not bind this exact A5 dev reference")
    match = value.get("match")
    if not isinstance(match, dict) or match.keys() != {"full", "tail"}:
        raise pred.PredictStop("sweep found no usable config assignment")
    return match


def tune(kernels, score, *, on_trial, unavailable=()):
    """Find an exact result, testing singles before pairs that changed bits."""
    from numpy import array_equal, uint32

    baseline = resolve(kernels, FULL)
    tail = resolve(kernels, TAIL)

    def try_variant(overrides):
        try:
            logits, metrics = score({**baseline, **overrides})
        except unavailable as exc:
            on_trial(serialize(overrides), {"unavailable": type(exc).__name__})
            return None
        on_trial(serialize(overrides), metrics)
        return logits, metrics

    baseline_logits, metrics = score(baseline)
    on_trial({}, metrics)
    if metrics["bit_identical_rows"] == pred.DEV_BATCH:
        return {"full": serialize(baseline), "tail": serialize(tail)}

    changed = {}
    baseline_bits = baseline_logits.view(uint32)
    for name, kernel in kernels.items():
        for config in kernel.configs:
            if config is baseline[name]:
                continue
            attempt = try_variant({name: config})
            if attempt is None:
                continue
            logits, metrics = attempt
            if metrics["bit_identical_rows"] == pred.DEV_BATCH:
                return {"full": serialize({**baseline, name: config}), "tail": serialize(tail)}
            if not array_equal(logits.view(uint32), baseline_bits):
                changed.setdefault(name, []).append(config)

    for left, right in combinations(changed, 2):
        for a, b in product(changed[left], changed[right]):
            overrides = {left: a, right: b}
            attempt = try_variant(overrides)
            if attempt is not None and attempt[1]["bit_identical_rows"] == pred.DEV_BATCH:
                return {"full": serialize({**baseline, **overrides}), "tail": serialize(tail)}
    return None
