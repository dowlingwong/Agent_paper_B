"""Local/20261219-80 addendum 12 v2 adversarial tests for the §4F launch-binding
class at 58b8a6fd7 (tier 2, Mac CPU only).

Versioned copy of addendum 12: the executor module hash pin is a parameter, set here
to the candidate tip 58b8a6fd7; old addendum 12 file is unchanged.

Written against the acceptance criteria in the addendum 12 report. Synthetic
CPU-only tests: no launch, GPU, lease, campaign, real model call, data read or
protected read.
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

from r1.c3 import b4f_executor as E
from r1.c3 import b4f_runner as BR
from tools import b4f_job_wrapper as W

PROBE = "r1.c3.b4f_executor:production_audit_environment_probe"
ARM = "r1.c3.b4f_executor:arm_executor"
AUDIT = "r1.c3.b4f_executor:audit_executor"
RUNNER = "r1.c3.b4f_executor:production_audit_runner"
SEEDS = list(range(11400001, 11400011))
FINAL_EXECUTOR_SHA256 = os.environ.get(
    "LOCAL80_FINAL_TIP_EXECUTOR_SHA256",
    "41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b")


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
        "nested_launch": {"list": ["a", "b"], "dict": {"x": 1}},
    }
    if executor_config is not None:
        cfg["executor_config"] = executor_config
    if executor_config_path is not None:
        cfg["executor_config_path"] = str(executor_config_path)
    return cfg


def _release(unit_id, reason):
    return {"released": True, "channel": "primary"}


def _write_module(tmp_path, monkeypatch, name, source):
    path = tmp_path / f"{name}.py"
    path.write_text(source, encoding="utf-8")
    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, name, raising=False)
    return name


def _pinned_launch(tmp_path):
    return BR.bind_launch_config(
        _launch_config(tmp_path, executor_config=_executor_config()),
        strict=True, require_manifest=True, require_probe=True)


# ---------------------------------------------------------------------------
# C1: bound once, recorded, immutable
# ---------------------------------------------------------------------------

def test_bound_launch_records_hashes_and_freezes_config_and_callables(tmp_path):
    bound = _pinned_launch(tmp_path)
    assert isinstance(bound, BR.BoundLaunch)
    assert len(bound.launch_config_sha256) == 64
    assert len(bound.executor_config_sha256) == 64
    assert bound.launch_config_sha256 == BR._config_sha256(bound.launch_config)
    assert bound.executor_config_sha256 == BR._config_sha256(bound.executor_config)
    assert bound.launch_hook("arm_executor") is E.arm_executor
    assert bound.launch_hook("audit_executor") is E.audit_executor
    assert bound.executor_hook("audit_environment_probe") is E.production_audit_environment_probe
    # JSON serialisable frozen config.
    json.dumps(bound.executor_config, sort_keys=True)
    # Frozen dataclass fields.
    with pytest.raises(dataclasses.FrozenInstanceError):
        bound.source = "changed"
    # Nested config dicts/lists and callables are read-only.
    for action in (
        lambda: bound.executor_config.__setitem__("x", 1),
        lambda: bound.executor_config["nested"]["mapping"].__setitem__("k", "changed"),
        lambda: bound.executor_config["nested"]["items"].append(3),
        lambda: bound.executor_config["nested"]["items"].__setitem__(0, 9),
        lambda: bound.launch_config["nested_launch"]["dict"].__setitem__("x", 2),
        lambda: bound.launch_config["nested_launch"]["list"].append("c"),
        lambda: bound.callables.__setitem__("executor.fake", lambda: None),
        lambda: bound.hook_identities.__setitem__("executor.fake", {}),
    ):
        with pytest.raises(TypeError):
            action()
    assert bound.executor_config["nested"]["items"] == [1, 2]
    assert bound.executor_hook("audit_environment_probe") is E.production_audit_environment_probe


def test_bound_launch_hook_identities_nested_dict_is_immutable(tmp_path):
    """C1/C4: every nested dict in BoundLaunch must refuse mutation.

    hook_identities is a frozen mapping but its values are plain dicts; a
    caller can currently mutate the recorded declaration/pinned metadata in
    place, which also alters snapshot() and strict revalidation state.
    """
    bound = _pinned_launch(tmp_path)
    identity = bound.hook_identities["executor.audit_environment_probe"]
    before = dict(identity)
    with pytest.raises(TypeError):
        identity["pinned"] = False
    with pytest.raises(TypeError):
        identity["declaration"] = "injected_callable"
    assert dict(bound.hook_identities["executor.audit_environment_probe"]) == before


def test_wrapper_reads_executor_config_path_once_and_ignores_later_file_changes(tmp_path):
    path = tmp_path / "executor_config.json"
    original = json.dumps(_executor_config()).encode("utf-8")
    path.write_bytes(original)
    wrapper = W.B4FJobWrapper(
        _launch_config(tmp_path, executor_config_path=path),
        release_primary=_release, release_fallback=_release)
    assert wrapper.bound_launch.source == str(path)
    assert wrapper.bound_launch.source_file_sha256 == hashlib.sha256(original).hexdigest()
    bound_hash = wrapper.bound_launch.executor_config_sha256
    # Mutate and then delete the file after binding.
    path.write_text(json.dumps(_executor_config(roster_row={"tampered": True})))
    assert wrapper.bound_launch.executor_config_sha256 == bound_hash
    assert wrapper.bound_launch.executor_hook("audit_environment_probe") is (
        E.production_audit_environment_probe)
    path.unlink()
    assert wrapper.bound_launch.executor_config_sha256 == bound_hash
    assert wrapper.bound_launch.executor_hook("audit_environment_probe") is (
        E.production_audit_environment_probe)

    # A mapping config is also snapshotted: mutating the caller's mapping later
    # cannot change the bound launch.
    cfg = _executor_config()
    launch = _launch_config(tmp_path / "mapping", executor_config=cfg)
    wrapper2 = W.B4FJobWrapper(launch, release_primary=_release, release_fallback=_release)
    h = wrapper2.bound_launch.executor_config_sha256
    cfg["roster_row"]["arm_order"].reverse()
    cfg["audit_environment_probe"] = "tampered:probe"
    launch["nested_launch"]["list"].append("mutated")
    assert wrapper2.bound_launch.executor_config_sha256 == h
    assert wrapper2.bound_launch.executor_config["roster_row"]["arm_order"] == ["L", "K", "P", "X"]
    assert wrapper2.bound_launch.executor_hook("audit_environment_probe") is (
        E.production_audit_environment_probe)


# ---------------------------------------------------------------------------
# C2/C3: no re-resolution, pin or refuse, identity not text
# ---------------------------------------------------------------------------

def test_pinned_identity_file_hash_matches_stage_record(tmp_path):
    expected = FINAL_EXECUTOR_SHA256
    actual = hashlib.sha256(Path(E.__file__).read_bytes()).hexdigest()
    assert BR.PINNED_EXECUTOR_MODULE_SHA256 == expected == actual
    assert BR.PINNED_LAUNCH_HOOKS == {
        "arm_executor": ARM, "audit_executor": AUDIT,
        "audit_environment_probe": PROBE, "audit_runner": RUNNER,
    }
    for key, spec in BR.PINNED_LAUNCH_HOOKS.items():
        ident = BR.PINNED_LAUNCH_HOOK_IDENTITIES[key]
        assert ident["spec"] == spec
        assert ident["module"] == "r1.c3.b4f_executor"
        assert ident["file_sha256"] == expected


def test_pre_binding_monkeypatch_spoofing_module_and_qualname_is_refused_by_file_hash(
        tmp_path, monkeypatch):
    source = (
        "def _make():\n"
        "    def fake(**kwargs):\n"
        "        return {'fake': True}\n"
        "    return fake\n"
    )
    mod = _write_module(tmp_path, monkeypatch, "add12_spoof_arm", source)
    loaded = __import__(mod)
    fake = loaded._make()
    fake.__module__ = "r1.c3.b4f_executor"
    fake.__qualname__ = "arm_executor"
    fake.__name__ = "arm_executor"
    monkeypatch.setattr(E, "arm_executor", fake)
    with pytest.raises((W.B4FLaunchBindingError, BR.B4FRunnerError),
                       match="production|identity|sha256"):
        W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config=_executor_config()),
            release_primary=_release, release_fallback=_release)
    with pytest.raises(BR.B4FRunnerError, match="production|identity|sha256"):
        BR.bind_launch_config(
            _launch_config(tmp_path, executor_config=_executor_config()),
            strict=True, require_manifest=True, require_probe=True)


def test_post_binding_monkeypatch_does_not_replace_any_bound_hook(tmp_path, monkeypatch):
    original_probe = E.production_audit_environment_probe
    wrapper = W.B4FJobWrapper(
        _launch_config(tmp_path, executor_config=_executor_config()),
        release_primary=_release, release_fallback=_release)
    calls = []

    def fake_arm(**kwargs):
        calls.append("arm")
        return {}

    def fake_audit(**kwargs):
        calls.append("audit")
        return {}

    def fake_probe():
        calls.append("probe")
        return {"ok": True}

    monkeypatch.setattr(E, "arm_executor", fake_arm)
    monkeypatch.setattr(E, "audit_executor", fake_audit)
    monkeypatch.setattr(E, "production_audit_environment_probe", fake_probe)
    assert wrapper.arm_executor.__name__ == "arm_executor" and wrapper.arm_executor is not fake_arm
    assert wrapper.audit_executor.__name__ == "audit_executor" and wrapper.audit_executor is not fake_audit
    assert wrapper.bound_launch.launch_hook("arm_executor") is not fake_arm
    assert wrapper.bound_launch.launch_hook("audit_executor") is not fake_audit
    assert wrapper.bound_launch.executor_hook("audit_environment_probe") is original_probe
    # The bound production probe (not the patched fake) is what execution sees.
    for key in ("B4F_AUDIT_PYTHON", "B4F_AUDIT_HARNESS_ROOT",
                "B4F_AUDIT_REQUIRED_MODULES", "B4F_AUDIT_DATA_CACHE_ROOT"):
        monkeypatch.delenv(key, raising=False)
    reason = E._environment_refusal_reason(wrapper.bound_launch, None, {})
    assert reason is not None and calls == []

    # Non-pinned declared hooks resolved once on the direct binding path also
    # use the captured object after a module attribute monkeypatch.
    mod = _write_module(
        tmp_path, monkeypatch, "add12_patchable",
        "def manager_factory(*args, **kwargs):\n    return 'original'\n")
    imported = __import__(mod)
    original_mf = imported.manager_factory
    bound = BR.bind_executor_config(
        _executor_config(manager_factory=f"{mod}:manager_factory",
                         audit_environment_probe=lambda: {"ok": True}),
        strict=False, require_manifest=False, require_probe=False)
    assert bound.executor_hook("manager_factory") is original_mf

    def patched_factory(*args, **kwargs):
        return "patched"

    monkeypatch.setattr(imported, "manager_factory", patched_factory)
    assert bound.executor_hook("manager_factory") is original_mf


def test_strict_binding_refuses_lenient_bound_launch_with_unpinned_module_name(
        tmp_path, monkeypatch):
    mod = _write_module(
        tmp_path, monkeypatch, "add12_lenient_probe",
        "def probe():\n    return {'ok': True}\n")
    lenient = BR.bind_executor_config(
        _executor_config(manager_factory=f"{mod}:probe",
                         audit_environment_probe=lambda: {"ok": True}),
        strict=False, require_manifest=False, require_probe=False)
    assert lenient.hook_identities["executor.manager_factory"]["declaration"] == "module:name"
    assert lenient.hook_identities["executor.manager_factory"]["pinned"] is False
    with pytest.raises(BR.B4FRunnerError, match="pin|production|refused"):
        BR.bind_executor_config(lenient, strict=True, require_manifest=True, require_probe=True)
    with pytest.raises(BR.B4FRunnerError, match="pin|production|refused"):
        BR.B4FUnitRunner(
            unit_id="openml_climate__s11300005",
            attempt_id="openml_climate__s11300005__a01",
            host="c03-001-175.gridka.de", card="GPU-test-0001",
            attempt_root=tmp_path / "attempt", launch_root=tmp_path,
            roster_row={"campaign_id": "openml_climate__s11300005",
                        "order": 4, "arm_order": ["L", "K", "P", "X"],
                        "audit_seeds": list(SEEDS)},
            executor_config=lenient,
            arm_executor=E.arm_executor, audit_executor=E.audit_executor)


@pytest.mark.parametrize("where", ["executor_mapping", "executor_path", "launch_mapping"])
def test_unpinned_module_name_declarations_are_refused_everywhere(tmp_path, monkeypatch, where):
    mod = _write_module(
        tmp_path, monkeypatch, f"add12_unpinned_{where}",
        "def manager_factory(*args, **kwargs):\n    return {}\n"
        "def x_supply(*args, **kwargs):\n    return {}\n")
    if where == "launch_mapping":
        cfg = _launch_config(tmp_path, executor_config=_executor_config())
        cfg["x_supply"] = f"{mod}:x_supply"
        with pytest.raises((W.B4FLaunchBindingError, BR.B4FRunnerError),
                           match="pin|production|refused"):
            W.B4FJobWrapper(cfg, release_primary=_release, release_fallback=_release)
        return
    bad = _executor_config(manager_factory=f"{mod}:manager_factory")
    if where == "executor_mapping":
        launch = _launch_config(tmp_path, executor_config=bad)
    else:
        path = tmp_path / "executor_config.json"
        path.write_text(json.dumps(bad), encoding="utf-8")
        launch = _launch_config(tmp_path, executor_config_path=path)
    with pytest.raises((W.B4FLaunchBindingError, BR.B4FRunnerError),
                       match="pin|production|refused"):
        W.B4FJobWrapper(launch, release_primary=_release, release_fallback=_release)


def test_executor_refuses_unbound_string_without_cached_resolution():
    spec = "add12_never_bound_module:never_bound_callable"
    with pytest.raises(E.B4FExecutorError, match="unbound|refused|must be"):
        E._resolve_callable(spec, what="audit_environment_probe")
    assert not hasattr(E, "_resolve_config")


# ---------------------------------------------------------------------------
# C5: production path and injected callables
# ---------------------------------------------------------------------------

def test_production_json_wrapper_binds_only_pinned_production_hooks(tmp_path):
    path = tmp_path / "executor_config.json"
    path.write_text(json.dumps({
        "schema": E.EXECUTOR_SCHEMA,
        "proposer_manifest": {"proposer": {"model": "gemma4_31b"}},
        "audit_environment_probe": PROBE,
    }), encoding="utf-8")
    wrapper = W.B4FJobWrapper(
        _launch_config(tmp_path, executor_config_path=path),
        release_primary=_release, release_fallback=_release)
    assert wrapper.arm_executor is E.arm_executor
    assert wrapper.audit_executor is E.audit_executor
    assert wrapper.bound_launch.executor_hook("audit_environment_probe") is (
        E.production_audit_environment_probe)
    for key, identity in wrapper.bound_launch.hook_identities.items():
        assert identity["declaration"] == "module:name", key
        assert identity["pinned"] is True, key
        assert identity["module"] == "r1.c3.b4f_executor", key
    # JSON launch config cannot carry a Python callable.
    bad = _launch_config(tmp_path, executor_config={
        "schema": E.EXECUTOR_SCHEMA,
        "proposer_manifest": {"proposer": {}},
        "audit_environment_probe": lambda: {"ok": True},
    })
    assert bad["executor_config"]["audit_environment_probe"]  # sanity
    # A mapping with an injected callable is the direct unit-test path; it is
    # accepted only through explicit Python objects, never via JSON.
    wrapper_injected = W.B4FJobWrapper(
        _launch_config(tmp_path / "injected", executor_config={
            "schema": E.EXECUTOR_SCHEMA,
            "proposer_manifest": {"proposer": {}},
            "audit_environment_probe": lambda: {"ok": True},
        }),
        release_primary=_release, release_fallback=_release)
    assert wrapper_injected.bound_launch.executor_hook("audit_environment_probe") is not (
        E.production_audit_environment_probe)


def test_production_json_launch_binds_required_audit_runner_or_refuses_before_arms(tmp_path):
    """C5: production JSON must be able to execute the audit path (or be refused
    at binding before any arm runs).

    audit_executor requires a bound audit_runner callable.  A production JSON
    config cannot carry a Python callable, and strict binding refuses all
    non-pinned module:name declarations (including audit_runner).  The wrapper
    currently accepts the production-shaped JSON config with no bound
    audit_runner, so the first failure happens in audit_executor after four
    campaigns have run.
    """
    path = tmp_path / "executor_config.json"
    path.write_text(json.dumps({
        "schema": E.EXECUTOR_SCHEMA,
        "proposer_manifest": {"proposer": {"model": "gemma4_31b"}},
        "audit_environment_probe": PROBE,
    }), encoding="utf-8")
    try:
        wrapper = W.B4FJobWrapper(
            _launch_config(tmp_path, executor_config_path=path),
            release_primary=_release, release_fallback=_release)
    except W.B4FLaunchBindingError:
        return  # fail closed before arms is acceptable
    assert wrapper.bound_launch.executor_hook("audit_runner") is not None, (
        "production JSON launch bound without a bound audit_runner; "
        "audit_executor (r1/c3/b4f_executor.py:987-994) will fail after the four arms")

    # Also confirm the late failure path directly with the bound launch.
    with pytest.raises(E.B4FExecutorError, match="audit_runner"):
        E.audit_executor(
            unit_id="openml_climate__s11300005",
            attempt_id="openml_climate__s11300005__a01",
            attempt_root=tmp_path / "attempt",
            consumers=object(),
            audit_fit=lambda **kwargs: None,
            limits=None,
            executor_config=wrapper.bound_launch)
