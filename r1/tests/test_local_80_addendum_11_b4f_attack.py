"""Local/20261219-80 addendum 11 adversarial tests for the §4F launch-path
hook resolution/pinning at a0c5183f3 (tier 2, Mac CPU only).

Covers the four requested attacks: a same-named callable in another module, an
alias or re-export of the production function under a different path, a hook
monkeypatched after binding, and a declaration supplied only through
``executor_config_path``.

Synthetic CPU-only tests: no launch, GPU, lease, campaign, real model call,
data read or protected read.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import pytest

from r1.c3 import b4f_executor as E
from r1.c3 import b4f_runner as BR
from r1.c3 import b4f_guards as G
from tools import b4f_job_wrapper as W

PROBE = "r1.c3.b4f_executor:production_audit_environment_probe"
ARM = "r1.c3.b4f_executor:arm_executor"
AUDIT = "r1.c3.b4f_executor:audit_executor"
SEEDS = list(range(11400001, 11400011))

_SAME_NAMES_SOURCE = '''\
"""Same-named callables in a non-production module (addendum 11 attack helper)."""

def arm_executor(**kwargs):
    return {"module": "same_names", "which": "arm_executor"}

def audit_executor(**kwargs):
    return {"module": "same_names", "which": "audit_executor"}

def production_audit_environment_probe():
    return {"ok": True, "module": "same_names"}

def manager_factory(*args, **kwargs):
    return {"module": "same_names", "which": "manager_factory"}

def worker_factory(*args, **kwargs):
    return {"module": "same_names", "which": "worker_factory"}

def x_supply(*args, **kwargs):
    return {"vector": [], "version": "same_names/v1"}

def audit_runner(*args, **kwargs):
    return []

def tokenizers():
    return {}
'''

_ALIAS_SOURCE = '''\
"""Alias/re-export of production §4F hooks under a different module path."""

from r1.c3.b4f_executor import (
    arm_executor,
    audit_executor,
    production_audit_environment_probe,
)
'''

_PATCHABLE_SOURCE = '''\
"""Hook module used to test a post-binding monkeypatch."""

ORIGINAL = object()

def manager_factory(*args, **kwargs):
    return "original-manager-factory"

def x_supply(*args, **kwargs):
    return {"version": "original-x-supply"}
'''


def _write_module(tmp_path, monkeypatch, name, source):
    path = tmp_path / f"{name}.py"
    path.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, name, raising=False)
    return name


def _executor_config(**overrides):
    cfg = {
        "schema": E.EXECUTOR_SCHEMA,
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe": PROBE,
    }
    cfg.update(overrides)
    return cfg


def _launch_config(tmp_path, *, executor_config=None, executor_config_path=None):
    cfg = {
        "unit_id": "openml_climate__s11300005",
        "attempt_id": "openml_climate__s11300005__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": str(tmp_path / "attempt"),
        "heartbeat_path": str(tmp_path / "heartbeat.json"),
        "host_free_bytes": {},
        "host_free_entries": {},
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "gate.json"),
        "arm_executor": ARM,
        "audit_executor": AUDIT,
    }
    if executor_config is not None:
        cfg["executor_config"] = executor_config
    if executor_config_path is not None:
        cfg["executor_config_path"] = str(executor_config_path)
    return cfg


def _runner_kwargs(tmp_path, **overrides):
    row = {
        "campaign_id": "openml_climate__s11300005",
        "task": "openml_climate",
        "start_seed": 11300005,
        "order": 4,
        "arm_order": ["L", "K", "P", "X"],
        "audit_seeds": list(SEEDS),
    }
    kw = {
        "unit_id": row["campaign_id"],
        "attempt_id": f"{row['campaign_id']}__a01",
        "host": "c03-001-175.gridka.de",
        "card": "GPU-test-0001",
        "attempt_root": tmp_path / "attempt",
        "launch_root": tmp_path,
        "roster_row": row,
        "budget_state_path": tmp_path / "budget.json",
        "storage_state_path": tmp_path / "storage.json",
        "audit_state_path": tmp_path / "audit.json",
        "weight_gate_state_path": tmp_path / "gate.json",
        "release_primary": lambda unit_id, reason: {"released": True},
        "release_fallback": lambda unit_id, reason: {"released": True},
        "arm_executor": ARM,
        "audit_executor": AUDIT,
        "deadman_poll_interval_s": 0.05,
    }
    kw.update(overrides)
    return kw


def _release(unit_id, reason):
    return {"released": True, "channel": "primary"}


# ---------------------------------------------------------------------------
# Pinned production hooks: same-named callable in another module / alias path
# ---------------------------------------------------------------------------

def test_wrapper_refuses_same_named_and_alias_production_hooks(tmp_path, monkeypatch):
    same = _write_module(tmp_path, monkeypatch, "add11_same_names_wrapper",
                         _SAME_NAMES_SOURCE)
    alias = _write_module(tmp_path, monkeypatch, "add11_alias_wrapper", _ALIAS_SOURCE)
    for key, same_attr, alias_attr in (
        ("arm_executor", "arm_executor", "arm_executor"),
        ("audit_executor", "audit_executor", "audit_executor"),
    ):
        for spec in (f"{same}:{same_attr}", f"{alias}:{alias_attr}"):
            cfg = _launch_config(tmp_path, executor_config=_executor_config())
            cfg[key] = spec
            with pytest.raises(W.B4FLaunchBindingError,
                               match="production|callable|resolve|unavailable"):
                W.B4FJobWrapper(cfg, release_primary=_release,
                                release_fallback=_release)
    for spec in (f"{same}:production_audit_environment_probe",
                 f"{alias}:production_audit_environment_probe"):
        cfg = _launch_config(
            tmp_path, executor_config=_executor_config(audit_environment_probe=spec))
        with pytest.raises(W.B4FLaunchBindingError,
                           match="production|callable|resolve|unavailable"):
            W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)
        path = tmp_path / "executor_config.json"
        path.write_text(json.dumps(
            _executor_config(audit_environment_probe=spec)), encoding="utf-8")
        cfg = _launch_config(tmp_path, executor_config_path=path)
        with pytest.raises(W.B4FLaunchBindingError,
                           match="production|callable|resolve|unavailable"):
            W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)


def test_runner_refuses_same_named_and_alias_production_hooks(tmp_path, monkeypatch):
    same = _write_module(tmp_path, monkeypatch, "add11_same_names_runner",
                         _SAME_NAMES_SOURCE)
    alias = _write_module(tmp_path, monkeypatch, "add11_alias_runner", _ALIAS_SOURCE)
    for key in ("arm_executor", "audit_executor"):
        for spec in (f"{same}:{key}", f"{alias}:{key}"):
            with pytest.raises(BR.B4FRunnerError,
                               match="production|callable|resolve|unavailable"):
                BR.B4FUnitRunner(**_runner_kwargs(tmp_path, **{key: spec}))
    for spec in (f"{same}:production_audit_environment_probe",
                 f"{alias}:production_audit_environment_probe"):
        with pytest.raises(BR.B4FRunnerError,
                           match="production|callable|resolve|unavailable"):
            BR.B4FUnitRunner(**_runner_kwargs(
                tmp_path, executor_config=_executor_config(
                    audit_environment_probe=spec)))
        path = tmp_path / "executor_config.json"
        path.write_text(json.dumps(
            _executor_config(audit_environment_probe=spec)), encoding="utf-8")
        with pytest.raises(BR.B4FRunnerError,
                           match="production|callable|resolve|unavailable"):
            BR.B4FUnitRunner(**_runner_kwargs(tmp_path, executor_config=path))


def test_pinned_hook_declared_only_via_executor_config_path_is_checked(tmp_path, monkeypatch):
    same = _write_module(tmp_path, monkeypatch, "add11_same_names_path",
                         _SAME_NAMES_SOURCE)
    alias = _write_module(tmp_path, monkeypatch, "add11_alias_path", _ALIAS_SOURCE)
    for bad in (
        {"audit_environment_probe": f"{alias}:production_audit_environment_probe"},
        {"audit_environment_probe": f"{same}:production_audit_environment_probe"},
        {"arm_executor": f"{alias}:arm_executor"},
        {"audit_executor": f"{same}:audit_executor"},
    ):
        path = tmp_path / "executor_config.json"
        path.write_text(json.dumps(_executor_config(**bad)), encoding="utf-8")
        cfg = _launch_config(tmp_path, executor_config_path=path)
        with pytest.raises(W.B4FLaunchBindingError,
                           match="production|callable|resolve|unavailable"):
            W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)
        with pytest.raises(BR.B4FRunnerError,
                           match="production|callable|resolve|unavailable"):
            BR.B4FUnitRunner(**_runner_kwargs(tmp_path, executor_config=path))


# ---------------------------------------------------------------------------
# Every other declared hook on the launch path (non-pinned keys)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("hook", [
    "manager_factory", "worker_factory", "x_supply", "audit_runner", "tokenizers",
])
def test_other_declared_hooks_refuse_same_named_callables(
        tmp_path, monkeypatch, hook):
    """The class-level rule says every module:name declaration on the launch
    path is pinned to its stage-record production identity.  For the declared
    hooks other than the three in PINNED_LAUNCH_HOOKS, a same-named callable in
    another module is accepted by both bindings instead of being pinned or
    refused."""
    same = _write_module(tmp_path, monkeypatch, f"add11_same_{hook}", _SAME_NAMES_SOURCE)
    spec = f"{same}:{hook}"
    cfg = _executor_config(**{hook: spec})
    with pytest.raises((W.B4FLaunchBindingError, BR.B4FRunnerError),
                       match="production|bind|refuse|pin"):
        W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config=cfg),
            release_primary=_release, release_fallback=_release)
    path = tmp_path / f"executor_config_{hook}.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    with pytest.raises((W.B4FLaunchBindingError, BR.B4FRunnerError),
                       match="production|bind|refuse|pin"):
        W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config_path=path),
            release_primary=_release, release_fallback=_release)
    with pytest.raises(BR.B4FRunnerError, match="production|bind|refuse|pin"):
        BR.B4FUnitRunner(**_runner_kwargs(tmp_path, executor_config=cfg))


# ---------------------------------------------------------------------------
# Hook monkeypatched after binding
# ---------------------------------------------------------------------------

def test_post_binding_monkeypatch_replaces_bound_production_probe(
        tmp_path, monkeypatch):
    """After wrapper/runner binding validates the exact production probe, a
    later monkeypatch of the production module attribute must not substitute a
    different probe on the execution path."""
    monkeypatch.delenv("B4F_AUDIT_PYTHON", raising=False)
    monkeypatch.delenv("B4F_AUDIT_HARNESS_ROOT", raising=False)
    cfg = _executor_config()
    wrapper = W.B4FJobWrapper(
        _launch_config(tmp_path, executor_config=cfg),
        release_primary=_release, release_fallback=_release)
    runner = BR.B4FUnitRunner(**_runner_kwargs(tmp_path, executor_config=cfg))
    # Binding validation has passed for both.
    assert callable(wrapper.audit_executor) and callable(runner.audit_executor)
    calls = []

    def patched_probe():
        calls.append("patched")
        return {"ok": True}

    monkeypatch.setattr(E, "production_audit_environment_probe", patched_probe)
    # Execution path helper used by audit_executor resolves the config string
    # again through b4f_executor._resolve_callable.
    result = E._environment_refusal_reason(runner.executor_config, None, {})
    assert calls == [], (
        "post-binding monkeypatch substituted the bound production probe on the "
        "execution path")
    assert result is not None, "the real production probe should refuse the missing env"


def test_post_binding_monkeypatch_replaces_declared_config_path_hook(
        tmp_path, monkeypatch):
    """A non-pinned hook declared only through executor_config_path is
    resolved again at execution; a post-binding monkeypatch of its module
    attribute replaces the bound callable."""
    mod = _write_module(tmp_path, monkeypatch, "add11_patchable",
                        _PATCHABLE_SOURCE)
    cfg = _executor_config(manager_factory=f"{mod}:manager_factory")
    path = tmp_path / "executor_config.json"
    path.write_text(json.dumps(cfg), encoding="utf-8")
    BR.B4FUnitRunner._validate_launch_executor_config(path)
    imported = __import__(mod)
    original = imported.manager_factory

    def patched_manager_factory(*args, **kwargs):
        return "patched-manager-factory"

    monkeypatch.setattr(imported, "manager_factory", patched_manager_factory)
    resolved = E._resolve_callable(cfg["manager_factory"], what="manager_factory")
    assert resolved is original, (
        "execution re-imports the declared hook string instead of using the "
        "callable resolved at binding")
