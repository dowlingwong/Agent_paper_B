"""Local/20261219-80 addendum 13 v2 adversarial re-check for the §4F launch
binding at 58b8a6fd7 (tier 2, Mac CPU only).

Versioned copy of addendum 13: the executor module hash pin is a parameter, set here
to the candidate tip 58b8a6fd7; old addendum 13 file is unchanged.

Covers only the two addendum 12 blockers and their class-level fixes:
1. BoundLaunch.hook_identities and every nested identity mapping are frozen;
   strict BoundLaunch revalidation re-checks the bound callable object itself.
2. production_audit_runner is pinned and required at binding; a production
   JSON launch binds the pinned default before any arm, and unpinned or
   aliased declarations fail closed.

Synthetic CPU-only tests: no launch, GPU, lease, campaign, real model call,
data read or protected read.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import stat
import sys
from pathlib import Path

import pytest

from r1.c3 import b4f_executor as E
from r1.c3 import b4f_guards as G
from r1.c3 import b4f_runner as BR
from tools import b4f_job_wrapper as W

TIP_SHA = os.environ.get(
    "LOCAL80_FINAL_TIP_EXECUTOR_SHA256",
    "41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b")
PROBE = "r1.c3.b4f_executor:production_audit_environment_probe"
ARM = "r1.c3.b4f_executor:arm_executor"
AUDIT = "r1.c3.b4f_executor:audit_executor"
RUNNER = "r1.c3.b4f_executor:production_audit_runner"
SEEDS = list(range(11400001, 11400011))


def _executor_config(**overrides):
    cfg = {
        "schema": E.EXECUTOR_SCHEMA,
        "proposer_manifest": {"proposer": {"model": "gemma4_31b"}},
        "audit_environment_probe": PROBE,
        "roster_row": {
            "campaign_id": "openml_climate__s11300005",
            "task": "openml_climate", "start_seed": 11300005, "order": 4,
            "arm_order": ["L", "K", "P", "X"], "audit_seeds": list(SEEDS),
        },
        "nested": {"items": [1, 2], "mapping": {"k": "v"}},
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
        "host_free_bytes": {"c03-001-175.gridka.de": 20 * 2**30},
        "host_free_entries": {"c03-001-175.gridka.de": 2_000_000},
        "refit_state_path": str(tmp_path / "refit.json"),
        "audit_state_path": str(tmp_path / "audit.json"),
        "weight_gate_state_path": str(tmp_path / "gate.json"),
        "arm_executor": ARM,
        "audit_executor": AUDIT,
        "release": {
            "primary": {"kind": "command", "argv": ["true"], "timeout_s": 5.0},
            "fallback": {"kind": "command", "argv": ["true"], "timeout_s": 5.0},
        },
    }
    if executor_config is not None:
        cfg["executor_config"] = executor_config
    if executor_config_path is not None:
        cfg["executor_config_path"] = str(executor_config_path)
    return cfg


def _release(unit_id, reason):
    return {"released": True, "channel": "primary"}


def _pinned_launch(tmp_path):
    return BR.bind_launch_config(
        _launch_config(tmp_path, executor_config=_executor_config()),
        strict=True, require_manifest=True, require_probe=True)


def _write_module(tmp_path, monkeypatch, name, source):
    path = tmp_path / f"{name}.py"
    path.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, name, raising=False)
    return name


# ---------------------------------------------------------------------------
# Blocker 1: nested identities frozen; strict revalidation uses the callable
# ---------------------------------------------------------------------------

def test_hook_identities_nested_maps_are_frozen_for_every_hook(tmp_path):
    bound = _pinned_launch(tmp_path)
    assert bound.hook_identities, "bound launch must record hook identities"
    for hook_key, identity in bound.hook_identities.items():
        before = dict(identity)
        with pytest.raises(TypeError):
            identity["pinned"] = False
        with pytest.raises(TypeError):
            identity["declaration"] = "injected_callable"
        with pytest.raises(TypeError):
            identity.update({"pinned": False})
        with pytest.raises(TypeError):
            identity.pop("pinned", None)
        with pytest.raises(TypeError):
            del identity["pinned"]
        with pytest.raises(TypeError):
            identity.setdefault("extra", {})
        assert dict(identity) == before, hook_key
        with pytest.raises(TypeError):
            bound.hook_identities[hook_key] = {}
    assert bound.hook_identities["executor.audit_environment_probe"]["pinned"] is True

    # snapshot() returns independent copies and cannot alter the bound object.
    snap = bound.snapshot()
    snap["hook_identities"]["executor.audit_environment_probe"]["pinned"] = False
    assert bound.hook_identities["executor.audit_environment_probe"]["pinned"] is True


def test_strict_revalidation_rechecks_bound_callable_not_identity_metadata(tmp_path):
    bound = _pinned_launch(tmp_path)
    # Metadata still says the pinned production probe, but the captured
    # callable object is replaced by a non-production function.
    def fake_probe():
        return {"ok": True}

    fake_bound = dataclasses.replace(
        bound,
        callables=dict(bound.callables) | {
            "executor.audit_environment_probe": fake_probe},
    )
    assert fake_bound.hook_identities["executor.audit_environment_probe"]["pinned"] is True
    assert fake_bound.hook_identities["executor.audit_environment_probe"]["declaration"] == "module:name"
    with pytest.raises(BR.B4FRunnerError, match="identity|production|refused"):
        BR.bind_executor_config(fake_bound, strict=True,
                                require_manifest=True, require_probe=True)
    with pytest.raises(BR.B4FRunnerError, match="identity|production|refused"):
        BR.B4FUnitRunner(
            unit_id="openml_climate__s11300005",
            attempt_id="openml_climate__s11300005__a01",
            host="c03-001-175.gridka.de", card="GPU-test-0001",
            attempt_root=tmp_path / "attempt", launch_root=tmp_path,
            roster_row={"campaign_id": "openml_climate__s11300005",
                        "order": 4, "arm_order": ["L", "K", "P", "X"],
                        "audit_seeds": list(SEEDS)},
            executor_config=fake_bound,
            arm_executor=E.arm_executor, audit_executor=E.audit_executor)


# ---------------------------------------------------------------------------
# Blocker 2: pinned and required production audit_runner
# ---------------------------------------------------------------------------

def test_tip_pin_and_audit_runner_identity_match_stage_record():
    actual = hashlib.sha256(Path(E.__file__).read_bytes()).hexdigest()
    assert BR.PINNED_EXECUTOR_MODULE_SHA256 == TIP_SHA == actual
    assert BR.PINNED_LAUNCH_HOOKS == {
        "arm_executor": ARM,
        "audit_executor": AUDIT,
        "audit_environment_probe": PROBE,
        "audit_runner": RUNNER,
    }
    for key, spec in BR.PINNED_LAUNCH_HOOKS.items():
        ident = BR.PINNED_LAUNCH_HOOK_IDENTITIES[key]
        assert ident["spec"] == spec
        assert ident["module"] == "r1.c3.b4f_executor"
        assert ident["file_sha256"] == TIP_SHA
    assert BR.PINNED_LAUNCH_HOOK_IDENTITIES["audit_runner"]["qualname"] == (
        "production_audit_runner")


def test_production_json_binds_pinned_audit_runner_default_before_arms(tmp_path):
    path = tmp_path / "executor_config.json"
    path.write_text(json.dumps(_executor_config()), encoding="utf-8")
    wrapper = W.B4FJobWrapper(
        _launch_config(tmp_path, executor_config_path=path),
        release_primary=_release, release_fallback=_release)
    bound = wrapper.bound_launch
    assert bound.executor_hook("audit_runner") is E.production_audit_runner
    identity = dict(bound.hook_identities["executor.audit_runner"])
    assert identity["declaration"] == "module:name"
    assert identity["pinned"] is True
    assert identity["module"] == "r1.c3.b4f_executor"
    assert identity["qualname"] == "production_audit_runner"
    assert identity["file_sha256"] == TIP_SHA
    runner = BR.B4FUnitRunner(
        unit_id="openml_climate__s11300005",
        attempt_id="openml_climate__s11300005__a01",
        host="c03-001-175.gridka.de", card="GPU-test-0001",
        attempt_root=tmp_path / "runner-attempt", launch_root=tmp_path,
        roster_row={"campaign_id": "openml_climate__s11300005",
                    "order": 4, "arm_order": ["L", "K", "P", "X"],
                    "audit_seeds": list(SEEDS)},
        executor_config=path,
        arm_executor=E.arm_executor, audit_executor=E.audit_executor)
    assert runner.bound_launch.executor_hook("audit_runner") is E.production_audit_runner

    explicit = tmp_path / "explicit_executor_config.json"
    explicit.write_text(json.dumps(_executor_config(audit_runner=RUNNER)),
                        encoding="utf-8")
    wrapper_explicit = W.B4FJobWrapper(
        _launch_config(tmp_path / "explicit", executor_config_path=explicit),
        release_primary=_release, release_fallback=_release)
    assert wrapper_explicit.bound_launch.executor_hook("audit_runner") is (
        E.production_audit_runner)


@pytest.mark.parametrize("declaration", [
    "os:getcwd",
    "alias_audit_runner:audit_runner",
    "same_name_audit_runner:production_audit_runner",
    "r1.c3.b4f_executor:PRODUCTION_AUDIT_RUNNER",
])
def test_unpinned_alias_or_noncallable_audit_runner_refused_before_arms(
        tmp_path, monkeypatch, declaration):
    if declaration.startswith("alias_"):
        mod = _write_module(
            tmp_path, monkeypatch, "alias_audit_runner",
            "from r1.c3.b4f_executor import production_audit_runner as audit_runner\n")
        assert mod
    if declaration.startswith("same_name_"):
        mod = _write_module(
            tmp_path, monkeypatch, "same_name_audit_runner",
            "def production_audit_runner(node, files, seeds):\n"
            "    return []\n")
        assert mod
    cfg = _executor_config(audit_runner=declaration)
    with pytest.raises((W.B4FLaunchBindingError, BR.B4FRunnerError),
                       match="production|identity|callable|resolve|refused|pin"):
        W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config=cfg),
            release_primary=_release, release_fallback=_release)
    with pytest.raises(BR.B4FRunnerError,
                       match="production|identity|callable|resolve|refused|pin"):
        BR.bind_executor_config(cfg, strict=True,
                                require_manifest=True, require_probe=True)


def test_production_audit_runner_refuses_environment_before_harness(
        tmp_path, monkeypatch):
    calls = []

    def fake_harness_runner(*args, **kwargs):
        calls.append((args, kwargs))
        raise AssertionError("harness_runner must not be reached on refusal")

    monkeypatch.setattr(E.G6, "harness_runner", fake_harness_runner)
    for key in ("B4F_AUDIT_PYTHON", "B4F_AUDIT_HARNESS_ROOT",
                "B4F_AUDIT_REQUIRED_MODULES", "B4F_AUDIT_DATA_CACHE_ROOT",
                "B4F_AUDIT_SCRATCH_ROOT"):
        monkeypatch.delenv(key, raising=False)
    with pytest.raises(G.B4FEnvironmentRefusal):
        E.production_audit_runner("digits_mlp", {"train.py": "x"}, [1])
    assert calls == []

    harness = tmp_path / "harness"
    harness.mkdir()
    fake_python = tmp_path / "fake-python"
    fake_python.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
    fake_python.chmod(fake_python.stat().st_mode | stat.S_IXUSR)
    monkeypatch.setenv("B4F_AUDIT_HARNESS_ROOT", str(harness))
    monkeypatch.setenv("B4F_AUDIT_PYTHON", str(fake_python))
    monkeypatch.setenv("B4F_AUDIT_REQUIRED_MODULES", "")
    with pytest.raises(G.B4FEnvironmentRefusal, match="interpreter"):
        E.production_audit_runner("digits_mlp", {"train.py": "x"}, [1])
    assert calls == []
