"""§4F admission-unit runner with launch-binding guards (tier 2 draft).

The runner owns one §4F admission unit = one start (four arms K/P/L/X on one
held A100 card, one HTCondor job).  It wires the §4F guard equivalents in
``r1.c3.b4f_guards`` into the actual execution path:

* storage base-admission and pre-attempt free bytes/entries checks
  (``B4FStorageGuard``) before the unit is admitted;
* budget admission ``B = 260 - S - Q >= U_max + R + H``
  (``B4FBudgetGuard``), which starts the independent dead-man timer on admit;
* heartbeat / watchdog ticks on held card-seconds (``budget.watchdog``), with
  an undercount/invalid telemetry STOP persisted before any release hook;
* settlement that stops the dead-man timer, keeps the clamped charge and the
  uncapped actual ledger, and withholds any scientific outcome after a STOP.

The actual arm search and audit work are injected as callables; this draft
binds the orchestration, admission, heartbeat, release and settlement paths
without launching a lease, model, GPU or data read.
"""
from __future__ import annotations

import copy
import hashlib
import importlib
import inspect
import json
import re
import sys
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import b4f_guards as G
from r1.c3 import b4f_consumers as CS
from r1.c3 import d3c_audit_isolation as AI


class B4FRunnerError(RuntimeError):
    """The §4F unit runner cannot proceed under the launch binding."""


class B4FUnitStop(RuntimeError):
    """add. 128 (controller path only): a unit stop observed between audit fits; the audit is interrupted."""


# add. 138 (Science clock-map ruling T1): accounting versions of the held-card charge of a clean confirmed
# release. Costs and headroom are compared only within one version; existing entries are v1 and stay so.
ACCOUNTING_V1 = "b4f-acct-v1-pre-release-sample"
ACCOUNTING_V2_T1 = "b4f-acct-v2-t1-through-confirmed-release"
ACCOUNTING_VERSIONS = (ACCOUNTING_V1, ACCOUNTING_V2_T1)


def _arm_cause(term: Mapping[str, Any]) -> str:
    """add. 128: the controller cause of an ineligible arm terminal (scope from b4f_controller.CAUSE_SCOPE)."""
    status, stop_class, error = term.get("status"), term.get("stop_class"), str(term.get("error") or "")
    if status == "STOP" and stop_class == "limit_hit":
        return "run_limit_hit"
    if status == "STOP" and stop_class == "fallback_stop":
        return "sidecar_fallback_stop"
    if status == "STOP" and stop_class == "digest_or_pin_drift":
        return "pin_drift"
    if status == "INFRASTRUCTURE_STOP" and stop_class == "transport_loss":
        return "proposer_transport_loss"
    if status == "INFRASTRUCTURE_STOP" and stop_class == "service_lost":
        return "sidecar_lost" if error.startswith("SidecarLost") else "proposer_service_lost"
    if status == "BUDGET_STOP":
        return "arm_budget_stop"
    return "invalid_search_terminal"


# Exact production identities declared in the §4F stage record
# (reports/20261219-4f-stage-record/execution_plan.json).  Launch-path
# module:name declarations are resolved at binding validation, must be
# callable, and must equal these identities by module, qualname and module
# file sha256 before any arm can run.
PRODUCTION_ARM_EXECUTOR = "r1.c3.b4f_executor:arm_executor"
PRODUCTION_AUDIT_EXECUTOR = "r1.c3.b4f_executor:audit_executor"
PRODUCTION_AUDIT_ENVIRONMENT_PROBE = (
    "r1.c3.b4f_executor:production_audit_environment_probe")
PRODUCTION_AUDIT_RUNNER = "r1.c3.b4f_executor:production_audit_runner"
PINNED_LAUNCH_HOOKS = {
    "arm_executor": PRODUCTION_ARM_EXECUTOR,
    "audit_executor": PRODUCTION_AUDIT_EXECUTOR,
    "audit_environment_probe": PRODUCTION_AUDIT_ENVIRONMENT_PROBE,
    "audit_runner": PRODUCTION_AUDIT_RUNNER,
}
# The stage-record code hash of the module that defines each pinned hook.
# Updated with the stage record at revision 8e; candidate for stage record 8h r3
# (compute/20261219-75 addendum 68: option-(b) manager and worker accounting; addendum 75:
# launch-path check_imported_harness; addendum 76: R3 meter conditions, N1 failed-attempt
# seal; addendum 78: R4 hardened pin-tree check, R5 audit root, N4 tree in the terminal).
# Historical, not used: the 8e value
# 41d68e8bd864257a1b5939c39cdc87e6537b3fda90598336c53c219aaa15607b, the add. 68 value
# ae158f3f9090632b4c21bbdefe853e9d423c926b7c57ff8caebe55b16f0cb3cb, the add. 75 value
# 0b18c777ec4b2206ea6bd7a98a20b8a09e3ec6f4e3b2c4b857ab12b9fda9a110 and the add. 76 value
# b8aa2e875984a613ab863ddc4ed5b308b95bd1d428b2a9e3942aed3672479e42, the add. 80 value
# c609d31d14d82dc7a556e34c13c59be06933f03c50066031c0728d401d07a578, the add. 82 value
# f2086cbd6b1deda368f048d42dbff50939d3ae7a54859c0465ca441e6cd7f25c.
# Addendum 83 item 3: r5 attempted-call denominator, send reservation, accounting STOP; it replaced
# c5eed2f974b6d325ae27cfabf0545c5315642240dd4f28eab03b43ea43bb4bfc.
# Addendum 87 R12: a refused retry ends INFRASTRUCTURE_STOP transport_loss (retryable).
PINNED_EXECUTOR_MODULE_SHA256 = (
    "6bac9e4e1538db60d80ea453459e77dd75af5fcd550ceea0d6438702295d3099")
PINNED_LAUNCH_HOOK_IDENTITIES = {
    "arm_executor": {
        "spec": PRODUCTION_ARM_EXECUTOR,
        "module": "r1.c3.b4f_executor",
        "qualname": "arm_executor",
        "file_sha256": PINNED_EXECUTOR_MODULE_SHA256,
    },
    "audit_executor": {
        "spec": PRODUCTION_AUDIT_EXECUTOR,
        "module": "r1.c3.b4f_executor",
        "qualname": "audit_executor",
        "file_sha256": PINNED_EXECUTOR_MODULE_SHA256,
    },
    "audit_environment_probe": {
        "spec": PRODUCTION_AUDIT_ENVIRONMENT_PROBE,
        "module": "r1.c3.b4f_executor",
        "qualname": "production_audit_environment_probe",
        "file_sha256": PINNED_EXECUTOR_MODULE_SHA256,
    },
    "audit_runner": {
        "spec": PRODUCTION_AUDIT_RUNNER,
        "module": "r1.c3.b4f_executor",
        "qualname": "production_audit_runner",
        "file_sha256": PINNED_EXECUTOR_MODULE_SHA256,
    },
}
DECLARED_EXECUTOR_CONFIG_HOOKS = frozenset({
    "arm_executor", "audit_executor", "audit_environment_probe",
    "x_supply", "manager_factory", "worker_factory", "tokenizers",
    "audit_runner",
})
_HOOK_KEY_SUFFIXES = (
    "_executor", "_factory", "_probe", "_runner", "_supply", "_hook",
    "_callable", "_loader", "_producer",
)
_MODULE_NAME_RE = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)*$")
_BOUND_CALLABLES: dict[str, Callable[..., Any]] = {}


class _FrozenDict(dict):
    """Read-only dict subclass that remains JSON-serialisable by the standard library."""

    def _readonly(self, *args: Any, **kwargs: Any) -> Any:
        raise TypeError("BoundLaunch configuration is immutable")

    __setitem__ = __delitem__ = clear = pop = popitem = setdefault = update = _readonly
    __ior__ = _readonly


class _FrozenList(list):
    """Read-only list subclass that keeps isinstance(..., list) behaviour."""

    def _readonly(self, *args: Any, **kwargs: Any) -> Any:
        raise TypeError("BoundLaunch configuration is immutable")

    __setitem__ = __delitem__ = append = extend = insert = pop = remove = clear = _readonly
    sort = reverse = __iadd__ = __imul__ = _readonly


def _freeze_config(value: Any) -> Any:
    if isinstance(value, Mapping):
        frozen = _FrozenDict()
        for key, item in value.items():
            dict.__setitem__(frozen, key, _freeze_config(item))
        return frozen
    if isinstance(value, list):
        frozen = _FrozenList()
        for item in value:
            list.append(frozen, _freeze_config(item))
        return frozen
    if isinstance(value, tuple):
        return tuple(_freeze_config(item) for item in value)
    if isinstance(value, set):
        return frozenset(_freeze_config(item) for item in value)
    try:
        return copy.deepcopy(value)
    except Exception:  # noqa: BLE001 - opaque objects stay by reference
        return value


def _sha256_file(path: str | Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _callable_identity(target: Callable[..., Any]) -> dict[str, Any]:
    module_name = str(getattr(target, "__module__", "") or "")
    qualname = str(getattr(target, "__qualname__", getattr(target, "__name__", "")) or "")
    source_file = None
    try:
        source_file = inspect.getsourcefile(target)
    except Exception:  # noqa: BLE001
        source_file = None
    if source_file is None:
        module = sys.modules.get(module_name)
        source_file = getattr(module, "__file__", None)
    file_sha256 = None
    if source_file:
        try:
            file_sha256 = _sha256_file(source_file)
        except OSError:
            file_sha256 = None
    return {"module": module_name, "qualname": qualname,
            "file_sha256": file_sha256}


def _digestable(value: Any) -> Any:
    if callable(value):
        return {"__callable__": _callable_identity(value)}
    if isinstance(value, Mapping):
        return {str(key): _digestable(value[key]) for key in sorted(value, key=str)}
    if isinstance(value, (list, tuple)):
        return [_digestable(item) for item in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return {"__repr__": repr(value)}


def _config_sha256(config: Mapping[str, Any]) -> str:
    blob = json.dumps(_digestable(config), sort_keys=True, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()


@dataclass(frozen=True, eq=False)
class BoundLaunch:
    """Immutable launch object holding frozen configs and resolved callables.

    Created once from the launch/executor configuration.  The wrapper, runner
    and executors consume only the callables captured here; they never import
    a hook string or re-read ``executor_config_path`` after binding.
    """

    launch_config: Mapping[str, Any]
    launch_config_sha256: str
    executor_config: Mapping[str, Any]
    executor_config_sha256: str
    source: str | None
    source_file_sha256: str | None
    callables: Mapping[str, Callable[..., Any]]
    hook_identities: Mapping[str, Mapping[str, Any]]

    def executor_hook(self, name: str) -> Callable[..., Any] | None:
        return self.callables.get(f"executor.{name}")

    def launch_hook(self, name: str) -> Callable[..., Any] | None:
        return self.callables.get(f"launch.{name}")

    def snapshot(self) -> dict[str, Any]:
        return {
            "schema": "paperb_b4f_bound_launch/v1",
            "source": self.source,
            "source_file_sha256": self.source_file_sha256,
            "launch_config_sha256": self.launch_config_sha256,
            "executor_config_sha256": self.executor_config_sha256,
            "hooks": {key: _callable_identity(value)
                      for key, value in sorted(self.callables.items())},
            "hook_identities": {key: dict(value)
                                for key, value in sorted(self.hook_identities.items())},
        }

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, BoundLaunch):
            return (self.launch_config_sha256 == other.launch_config_sha256
                    and self.executor_config_sha256 == other.executor_config_sha256
                    and self.source == other.source)
        if isinstance(other, (str, Path)):
            return self.source == str(other)
        if isinstance(other, Mapping):
            try:
                return self.executor_config_sha256 == _config_sha256(other)
            except (TypeError, ValueError):
                return False
        return NotImplemented

    __hash__ = object.__hash__


def _is_hook_key(key: str) -> bool:
    name = str(key).lower()
    return name in DECLARED_EXECUTOR_CONFIG_HOOKS or name.endswith(_HOOK_KEY_SUFFIXES)


def resolve_launch_hook(spec: Any, *, what: str,
                        pinned_spec: str | None = None,
                        key: str | None = None,
                        strict: bool = True) -> Callable[..., Any] | None:
    """Resolve one launch-path callable declaration at binding validation.

    Injected callables remain valid for direct unit tests.  A ``module:name``
    string is imported once and must resolve to a callable.  A hook with a
    stage-record production identity must match that identity by spec text,
    module, qualname and module file sha256.  In strict launch binding any
    other ``module:name`` declaration is refused.  Non-strict binding is the
    direct unit-test compatibility path; it still resolves and caches the
    target once into the bound-callable registry.
    """
    if spec is None:
        return None
    if callable(spec):
        return spec
    if not isinstance(spec, str) or spec.count(":") != 1:
        raise B4FRunnerError(
            f"{what} must be a callable or 'module:callable' launch hook (refused)")
    module_name, attr = spec.split(":", 1)
    if not _MODULE_NAME_RE.match(module_name) or not attr.isidentifier():
        raise B4FRunnerError(
            f"{what} must be 'module:callable' (refused; unresolvable declaration: {spec!r})")
    if key is None and pinned_spec is not None:
        for candidate, value in PINNED_LAUNCH_HOOKS.items():
            if value == pinned_spec:
                key = candidate
                break
    if key in PINNED_LAUNCH_HOOKS and pinned_spec is None:
        pinned_spec = PINNED_LAUNCH_HOOKS[key]
    try:
        module = importlib.import_module(module_name)
    except Exception as exc:  # noqa: BLE001 - any import failure refuses the binding
        raise B4FRunnerError(
            f"{what} module unavailable (refused; production identity pin required): "
            f"{type(exc).__name__}: {exc}") from exc
    target = getattr(module, attr, None)
    if not callable(target):
        raise B4FRunnerError(
            f"{what} does not resolve to a callable launch hook "
            f"(refused; production identity pin required): {spec}")
    if pinned_spec is not None:
        if spec != pinned_spec:
            raise B4FRunnerError(
                f"{what} must bind the exact production callable {pinned_spec}; "
                f"got {spec} (refused; production identity pin)")
        expected = PINNED_LAUNCH_HOOK_IDENTITIES.get(key or "")
        if expected is not None:
            found = _callable_identity(target)
            if (found["module"] != expected["module"]
                    or found["qualname"] != expected["qualname"]
                    or found["file_sha256"] != expected["file_sha256"]):
                raise B4FRunnerError(
                    f"{what} resolved object identity {found} differs from the "
                    f"stage-record production identity {expected} (refused; "
                    f"production identity pin)")
    elif strict:
        raise B4FRunnerError(
            f"{what} module:name declaration {spec!r} has no stage-record "
            f"production identity; refused (pin missing)")
    _BOUND_CALLABLES[spec] = target
    return target


def lookup_bound_callable(spec: str) -> Callable[..., Any] | None:
    """Return a callable captured at binding time; never re-import by string."""
    return _BOUND_CALLABLES.get(spec)


def _bind_hook_tree(config: Mapping[str, Any], *, prefix: str, strict: bool,
                    skip_keys: frozenset[str] = frozenset()
                    ) -> tuple[dict[str, Callable[..., Any]],
                               dict[str, dict[str, Any]]]:
    hooks: dict[str, Callable[..., Any]] = {}
    identities: dict[str, dict[str, Any]] = {}

    def visit(value: Any, path: str) -> None:
        if isinstance(value, Mapping):
            for key, item in value.items():
                key_str = str(key)
                if not path and key_str in skip_keys:
                    continue
                child = f"{path}.{key_str}" if path else key_str
                if _is_hook_key(key_str) and item is not None:
                    if key_str.lower() == "tokenizers" and isinstance(item, Mapping):
                        continue
                    if isinstance(item, Mapping):
                        raise B4FRunnerError(
                            f"{child} must be a callable or 'module:callable' "
                            f"launch hook (refused)")
                    target = resolve_launch_hook(
                        item, what=child, key=key_str, strict=strict)
                    if target is not None:
                        identity = _callable_identity(target)
                        identity["declaration"] = (
                            "module:name" if isinstance(item, str) else "injected_callable")
                        identity["pinned"] = key_str in PINNED_LAUNCH_HOOKS
                        hooks[f"{prefix}.{child}"] = target
                        identities[f"{prefix}.{child}"] = identity
                else:
                    visit(item, child)
        elif isinstance(value, (list, tuple)):
            for index, item in enumerate(value):
                visit(item, f"{path}[{index}]")

    visit(config, "")
    return hooks, identities


def _pin_default_audit_runner(hooks: dict[str, Callable[..., Any]],
                              identities: dict[str, dict[str, Any]]) -> None:
    """Bind the pinned production audit runner when no hook was declared.

    Production JSON cannot carry a Python callable.  The released production
    default is the pinned ``production_audit_runner`` identity; an unpinned
    ``module:name`` declaration is still refused by ``resolve_launch_hook``.
    """
    if "executor.audit_runner" in hooks:
        return
    target = resolve_launch_hook(
        PRODUCTION_AUDIT_RUNNER, what="executor_config.audit_runner",
        key="audit_runner", strict=True)
    if target is None:
        raise B4FRunnerError(
            "executor_config.audit_runner production default unavailable (refused)")
    identity = _callable_identity(target)
    identity["declaration"] = "module:name"
    identity["pinned"] = True
    hooks["executor.audit_runner"] = target
    identities["executor.audit_runner"] = identity


def _validate_bound_hook_identities(bound: BoundLaunch, *, strict: bool) -> None:
    """Re-check captured hook identities without trusting mutable metadata.

    ``hook_identities`` and its nested mappings are frozen at binding.  A
    pinned hook is re-checked against the stage-record production identity of
    the bound callable object itself; an unpinned ``module:name`` declaration
    is refused in strict mode.
    """
    for hook_key, identity in bound.hook_identities.items():
        if not isinstance(identity, Mapping):
            raise B4FRunnerError(
                f"{hook_key} hook identity must be a mapping (refused)")
        declaration = identity.get("declaration")
        pinned = identity.get("pinned") is True
        if declaration == "module:name":
            if strict and not pinned:
                raise B4FRunnerError(
                    f"{hook_key} module:name declaration has no stage-record "
                    f"production identity; refused (pin missing)")
            if pinned:
                base = str(hook_key).rsplit(".", 1)[-1]
                expected = PINNED_LAUNCH_HOOK_IDENTITIES.get(base)
                if expected is None or base not in PINNED_LAUNCH_HOOKS:
                    raise B4FRunnerError(
                        f"{hook_key} is pinned without a stage-record production "
                        f"identity; refused (production identity pin)")
                target = bound.callables.get(hook_key)
                if not callable(target):
                    raise B4FRunnerError(
                        f"{hook_key} pinned hook has no bound callable; "
                        f"refused (production identity pin)")
                found = _callable_identity(target)
                for field in ("module", "qualname", "file_sha256"):
                    if (found.get(field) != expected.get(field)
                            or identity.get(field) != expected.get(field)):
                        raise B4FRunnerError(
                            f"{hook_key} pinned identity differs from the "
                            f"stage-record production identity; refused "
                            f"(production identity pin)")


def _validate_bound_launch_requirements(bound: BoundLaunch, *,
                                        require_manifest: bool,
                                        require_probe: bool) -> None:
    raw = bound.executor_config
    if require_manifest:
        manifest = raw.get("proposer_manifest")
        if not isinstance(manifest, Mapping):
            raise B4FRunnerError(
                "executor_config.proposer_manifest is required for a launch unit")
    if require_probe:
        probe = bound.executor_hook("audit_environment_probe")
        runner_obj = bound.executor_hook("audit_runner")
        if probe is not None:
            if not callable(probe):
                raise B4FRunnerError(
                    "executor_config.audit_environment_probe is not a bound callable "
                    "(refused)")
        elif runner_obj is not None and (
                callable(getattr(runner_obj, "environment_probe", None))
                or callable(getattr(runner_obj, "preflight", None))):
            pass
        else:
            raise B4FRunnerError(
                "executor_config must bind an audit environment refusal producer in "
                "audit_environment_probe (or audit_runner.environment_probe/preflight)")


def bind_executor_config(executor_config: Any, *, strict: bool = True,
                         require_manifest: bool = False,
                         require_probe: bool = False,
                         source_path: str | None = None) -> BoundLaunch:
    """Bind an executor config once into an immutable :class:`BoundLaunch`."""
    if isinstance(executor_config, BoundLaunch):
        _validate_bound_hook_identities(executor_config, strict=strict)
        _validate_bound_launch_requirements(
            executor_config, require_manifest=require_manifest,
            require_probe=require_probe)
        return executor_config
    source = source_path
    source_file_sha256 = None
    if isinstance(executor_config, (str, Path)):
        path = Path(executor_config)
        if not path.is_file() or path.is_symlink():
            raise B4FRunnerError("executor_config_path is unreadable")
        try:
            raw_bytes = path.read_bytes()
            raw = json.loads(raw_bytes.decode("utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise B4FRunnerError("executor_config_path is unreadable") from exc
        source = str(path)
        source_file_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    elif isinstance(executor_config, Mapping):
        raw = dict(executor_config)
    else:
        raise B4FRunnerError("executor_config must be a mapping or JSON path")
    if not isinstance(raw, Mapping):
        raise B4FRunnerError("executor_config must be a mapping or JSON path")
    hooks, identities = _bind_hook_tree(raw, prefix="executor", strict=strict)
    _pin_default_audit_runner(hooks, identities)
    frozen_executor = _freeze_config(raw)
    empty_launch = _FrozenDict()
    bound = BoundLaunch(
        launch_config=empty_launch,
        launch_config_sha256=_config_sha256(empty_launch),
        executor_config=frozen_executor,
        executor_config_sha256=_config_sha256(frozen_executor),
        source=source,
        source_file_sha256=source_file_sha256,
        callables=_FrozenDict(hooks),
        hook_identities=_freeze_config(identities),
    )
    _validate_bound_launch_requirements(
        bound, require_manifest=require_manifest, require_probe=require_probe)
    return bound


def bind_launch_config(launch_config: Mapping[str, Any], *, strict: bool = True,
                       require_manifest: bool = True,
                       require_probe: bool = True) -> BoundLaunch:
    """Bind launch_config and its executor_config once into a BoundLaunch."""
    if not isinstance(launch_config, Mapping):
        raise B4FRunnerError("launch_config must be a mapping")
    raw_executor = launch_config.get("executor_config")
    source_path = None
    if raw_executor is None and launch_config.get("executor_config_path"):
        source_path = str(launch_config["executor_config_path"])
        raw_executor = source_path
    if raw_executor is None:
        raise B4FRunnerError(
            "launch_config.executor_config or executor_config_path is required "
            "for a launch unit")
    bound_executor = bind_executor_config(
        raw_executor, strict=strict, require_manifest=require_manifest,
        require_probe=require_probe, source_path=source_path)
    launch_hooks, launch_identities = _bind_hook_tree(
        launch_config, prefix="launch", strict=strict,
        skip_keys=frozenset({"executor_config", "executor_config_path"}))
    combined_hooks = dict(launch_hooks)
    combined_hooks.update({key: bound_executor.callables[key]
                           for key in bound_executor.callables})
    combined_identities = dict(launch_identities)
    combined_identities.update({key: bound_executor.hook_identities[key]
                                for key in bound_executor.hook_identities})
    frozen_launch = _freeze_config(dict(launch_config))
    return BoundLaunch(
        launch_config=frozen_launch,
        launch_config_sha256=_config_sha256(frozen_launch),
        executor_config=bound_executor.executor_config,
        executor_config_sha256=bound_executor.executor_config_sha256,
        source=bound_executor.source,
        source_file_sha256=bound_executor.source_file_sha256,
        callables=_FrozenDict(combined_hooks),
        hook_identities=_freeze_config(combined_identities),
    )


def _atomic_json(path: Path, data: Mapping[str, Any]) -> None:
    """Terminals, seals and settlements: the guard's durable writer (write, fsync, rename, fsync the
    directory; add. 129 item 4). The bytes are unchanged."""
    G._atomic_json(Path(path), data)


class B4FUnitRunner:
    """Run one §4F admission unit with §4F storage, budget and dead-man guards."""

    def __init__(self, *, unit_id: str, attempt_id: str, host: str, card: str,
                 attempt_root: str | Path, launch_root: str | Path | None = None,
                 roster_row: Mapping[str, Any] | None = None,
                 budget_state_path: str | Path | None = None,
                 storage_state_path: str | Path | None = None,
                 release_primary: Callable[[str, str], Any] | None = None,
                 release_fallback: Callable[[str, str], Any] | None = None,
                 stop_hook: Callable[[str, str], Mapping[str, Any] | None] | None = None,
                 clock: Callable[[], float] | None = None,
                 deadman_poll_interval_s: float = 1.0,
                 telemetry_probe: Callable[[], Mapping[str, Any]] | None = None,
                 cap_gpu_h: float = G.CAP_GPU_H,
                 arm_executor: Callable[..., Any] | None = None,
                 audit_executor: Callable[..., Any] | None = None,
                 path_policy: AI.PathPolicy | Mapping[str, Any] | None = None,
                 prior_unit_roots: tuple[str | Path, ...] = (),
                 prior_audit_roots: tuple[str | Path, ...] = (),
                 baseline_expected_sha256: str | None = None,
                 refit_state_path: str | Path | None = None,
                 audit_state_path: str | Path | None = None,
                 weight_gate_state_path: str | Path | None = None,
                 weight_gate_inputs: Mapping[str, Any] | None = None,
                 executor_config: Mapping[str, Any] | str | Path | None = None,
                 lane: Any = None, controller_link: Any = None, exclusive_path: bool = False,
                 accounting_version: str | None = None):
        if not unit_id or not attempt_id or not host or not card:
            raise B4FRunnerError("unit_id, attempt_id, host and card are required")
        # add. 80 C1: on an Ada lane the card is the binder's, already acquired and journaled;
        # the runner journals each campaign start and the confirmed release on the same lane.
        self.lane = lane
        if lane is not None:
            from r1.c3 import b4f_lane_launch as LL
            if type(lane) is not LL.LaneSession or lane.uuid is None or lane.uuid != str(card):
                raise B4FRunnerError("lane session must hold the bound card before the runner")
            if Path(attempt_root).resolve().parent != lane.attempts_root.resolve():
                raise B4FRunnerError("attempt_root must sit directly under the lane's attempts root")
        if not str(attempt_id).startswith(str(unit_id) + "__a"):
            raise B4FRunnerError("attempt_id must be '<unit_id>__a<NN>'")
        self.unit_id = str(unit_id)
        self.attempt_id = str(attempt_id)
        self.host = str(host)
        self.card = str(card)
        self.launch_root = str(launch_root) if launch_root is not None else None
        self.attempt_root = Path(attempt_root)
        self.roster_row = dict(roster_row) if roster_row is not None else None
        if self.roster_row is not None:
            row_unit = self.roster_row.get("campaign_id")
            if row_unit is not None and str(row_unit) != self.unit_id:
                raise B4FRunnerError("roster_row.campaign_id differs from unit_id")
        self.arm_order = self._arm_order()
        self.clock = clock or time.monotonic
        self.release_primary = release_primary
        self.release_fallback = release_fallback
        self.stop_hook = stop_hook or self._default_stop_hook
        self.telemetry_probe = telemetry_probe
        self.arm_executor = resolve_launch_hook(
            arm_executor, what="arm_executor", key="arm_executor",
            pinned_spec=PRODUCTION_ARM_EXECUTOR)
        self.audit_executor = resolve_launch_hook(
            audit_executor, what="audit_executor", key="audit_executor",
            pinned_spec=PRODUCTION_AUDIT_EXECUTOR)
        if path_policy is None:
            self.path_policy = AI.PathPolicy(permitted_read_roots=[self.attempt_root],
                                             permitted_write_roots=[self.attempt_root])
        elif isinstance(path_policy, AI.PathPolicy):
            self.path_policy = path_policy
        else:
            self.path_policy = AI.PathPolicy.from_mapping(path_policy)
        self.prior_unit_roots = tuple(prior_unit_roots)
        self.prior_audit_roots = tuple(prior_audit_roots)
        self.baseline_expected_sha256 = baseline_expected_sha256
        self.consumers: CS.B4FConsumerBoundary | None = None
        self.refit_guard = G.B4FRefitGuard(refit_state_path)
        self.audit_guard = G.B4FAuditGuard(audit_state_path)
        self.weight_gate = G.B4FLoadedWeightGate(weight_gate_state_path)
        self.weight_gate_inputs = (dict(weight_gate_inputs)
                                   if isinstance(weight_gate_inputs, Mapping) else None)
        self.bound_launch: BoundLaunch | None = None
        self.executor_config: BoundLaunch | None = None
        if executor_config is not None:
            bound = bind_executor_config(
                executor_config, strict=True, require_manifest=True,
                require_probe=True)
            self.bound_launch = bound
            self.executor_config = bound
        self.weight_gate_result: dict[str, Any] | None = None
        # Call sites: storage and budget guards are constructed before admission.
        self.storage = G.B4FStorageGuard(storage_state_path)
        self.budget = G.B4FBudgetGuard(
            budget_state_path,
            cap_gpu_h=cap_gpu_h,
            deadman_primary_release=release_primary,
            deadman_fallback_release=release_fallback,
            clock=self.clock,
            deadman_poll_interval_s=deadman_poll_interval_s,
            require_reconciled_ledger=True,
        )
        self.admitted = False
        self.terminal: dict[str, Any] | None = None
        self.admission_refusal: dict[str, Any] | None = None
        self.error: str | None = None
        self._release_confirmed = False
        self._release_results: list[dict[str, Any]] = []
        self._stop_event = threading.Event()
        self._stop_reason: str | None = None
        self._monitor_stop = threading.Event()
        self._monitor_thread: threading.Thread | None = None
        self._lock = threading.Lock()
        # add. 128 (INACTIVE: None on every existing path). A b4f_controller.UnitLink: durable per-arm seals,
        # the ladder checks before each arm, before the audit and between audit fits, the first unit stop,
        # audit completion and the fsynced settlement the independent controller binds.
        self.controller_link = controller_link
        if controller_link is not None:
            from r1.c3 import b4f_controller as BC
            if type(controller_link) is not BC.UnitLink or controller_link.unit_id != self.unit_id \
                    or controller_link.attempt_id != self.attempt_id:
                raise B4FRunnerError("controller_link must be the UnitLink of this unit and attempt")
        # add. 129 item 4 (INACTIVE: False on every existing path). The exclusive path REQUIRES the independent
        # controller (its UnitLink with the span's ladder): admission takes the ladder's held-card ceiling
        # instead of U_max = 3,600 card-s; the default settle path's budget STOP for isolated arm failures
        # (D18) cannot run because the controller path decides; scoring needs the authenticated finalization.
        self.exclusive_path = bool(exclusive_path)
        if self.exclusive_path and (controller_link is None or getattr(controller_link, "ladder", None) is None):
            raise B4FRunnerError("the exclusive path requires the controller link with the span's ladder")
        # add. 138 (Science clock-map ruling T1; INACTIVE on the default path). The accounting version names
        # how a clean confirmed release is charged; it is recorded in every settlement and in clock_state so
        # costs and headroom are compared only within one version. v1 = the pre-release sample (every existing
        # charge, receipt and ledger entry; unchanged, never rewritten). v2-t1 = max(the telemetry-inclusive
        # sample, cards x (confirmed release - started_at)), both values kept. The default path stays v1
        # until an authorized change selects v2-t1; the exclusive path has charged through release since
        # add. 133 and is v2-t1 only.
        version = (ACCOUNTING_V2_T1 if self.exclusive_path else ACCOUNTING_V1) \
            if accounting_version is None else str(accounting_version)
        if version not in ACCOUNTING_VERSIONS:
            raise B4FRunnerError(f"unknown accounting_version {version!r}")
        if self.exclusive_path and version != ACCOUNTING_V2_T1:
            raise B4FRunnerError("the exclusive path charges through the confirmed release (accounting v2-t1)")
        self.accounting_version = version

    def ladder_ceiling(self, acquisition_now: float) -> Any:
        """The ladder ceiling of this unit on the runner's clock (add. 129 item 2). The ladder is on the span
        (wall) clock; the remainder after the wall-clock delay since ``t_acq`` is carried to the runner clock,
        so the watchdog fires at the same instant on either clock."""
        if not self.exclusive_path:
            return None
        lad = self.controller_link.ladder
        late = max(0.0, float(self.controller_link.clock()) - float(lad.t_acq))
        ceiling = float(lad.held_card_ceiling_s) - G.HELD_CARDS * late
        if ceiling <= 0.0:
            raise G.B4FBudgetStop("ladder held-card ceiling already reached before admission")
        return G.LadderCeiling(t_acq=float(acquisition_now), ceiling_card_s=ceiling,
                               charge_bound_card_s=ceiling + G.RELEASE_RESERVE_CARD_SECONDS,
                               admission_reserve_gpu_s=float(lad.to_json()["admission_reserve_gpu_s"]),
                               F=float(lad.F))

    # ---- add. 128 controller path (inactive unless controller_link is given) ----
    def _link_stop(self, reason: str) -> None:
        if self._stop_reason is None:
            self._stop_reason = str(reason)
        self._stop_event.set()
        if self.controller_link is not None:
            self.controller_link.unit_stop(str(reason))

    def _stop_cause(self) -> str:
        """add. 129: one canonical cause for the unit journal. The watchdog persists ``budget_stop_<reason>``
        before ``heartbeat`` sets ``_stop_reason = <reason>``; a fit or settle racing between the two used to
        journal the prefixed form (the controller then cut with a differently spelled first cause)."""
        if self._stop_reason:
            return self._stop_reason
        raw = str(self.budget.state.get("stop_reason") or "unit_stopped")
        return raw[len("budget_stop_"):] if raw.startswith("budget_stop_") else raw

    def _link_check(self, phase: str) -> bool:
        """True when the ladder cuts the start at ``phase`` (the stop is recorded first)."""
        if self.controller_link is None:
            return False
        verdict = self.controller_link.check(phase)
        if verdict.get("action") != "continue":
            self._link_stop("ladder_" + str(verdict.get("reason")))
            return True
        return False

    def _link_audit_fit(self) -> Callable[..., Any]:
        link = self.controller_link
        fits = {"n": 0}

        def audit_fit(*, cpu_seconds: float) -> dict[str, Any]:
            # A unit stop from any source (watchdog, dead-man, ladder) ends the audit before the next fit.
            if self._stop_event.is_set() or self.budget.state.get("stopped"):
                self._link_stop(self._stop_cause())
                raise B4FUnitStop("unit stopped before an audit fit")
            if self._link_check("audit"):
                raise B4FUnitStop("audit deadline")
            result = self.charge_audit_fit(cpu_seconds=cpu_seconds)
            fits["n"] += 1
            link.audit_fit(fits["n"])
            return result
        audit_fit.fits = fits  # type: ignore[attr-defined]
        return audit_fit

    def _write_unit_terminal(self, record: Mapping[str, Any]) -> None:
        if self.controller_link is not None:
            from r1.c3 import b4f_durable as DU
            DU.atomic_json_durable(self.attempt_root / "terminal.json", record)
        else:
            _atomic_json(self.attempt_root / "terminal.json", record)

    @staticmethod
    def _load_executor_config(executor_config: Any) -> dict[str, Any]:
        if isinstance(executor_config, BoundLaunch):
            return dict(executor_config.executor_config)
        raw = executor_config
        if isinstance(raw, (str, Path)):
            try:
                raw = json.loads(Path(raw).read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise B4FRunnerError("executor_config is unreadable") from exc
        if not isinstance(raw, Mapping):
            raise B4FRunnerError("executor_config must be a mapping or JSON path")
        return dict(raw)

    @classmethod
    def _require_proposer_manifest(cls, executor_config: Any) -> None:
        """M1: a launch executor_config must bind proposer_manifest (no silent skip)."""
        if executor_config is None:
            raise B4FRunnerError("executor_config is required for a launch unit")
        raw = cls._load_executor_config(executor_config)
        manifest = raw.get("proposer_manifest")
        if not isinstance(manifest, Mapping):
            raise B4FRunnerError(
                "executor_config.proposer_manifest is required for a launch unit")

    @classmethod
    def _require_environment_probe(cls, executor_config: Any) -> None:
        """B9: a launch executor_config must bind a pre-fit environment-refusal producer."""
        if executor_config is None:
            raise B4FRunnerError(
                "executor_config is required for a launch unit (environment refusal producer)")
        bound = (executor_config if isinstance(executor_config, BoundLaunch)
                 else bind_executor_config(
                     executor_config, strict=False, require_manifest=False,
                     require_probe=False))
        _validate_bound_launch_requirements(
            bound, require_manifest=False, require_probe=True)

    @classmethod
    def _require_declared_hooks(cls, executor_config: Any) -> None:
        """Bind every declared hook in executor_config before any arm.

        Covers the arm/audit executors, the audit environment probe and any
        other declared hook field.  Strict launch binding refuses any
        ``module:name`` declaration that has no stage-record production
        identity.
        """
        if executor_config is None:
            raise B4FRunnerError("executor_config is required for a launch unit")
        bind_executor_config(executor_config, strict=True,
                             require_manifest=False, require_probe=False)

    @classmethod
    def _validate_launch_executor_config(cls, executor_config: Any) -> BoundLaunch:
        """Bind/normalise an executor_config once (direct unit-test compatibility).

        Launch admission always goes through strict :func:`bind_executor_config`
        from the wrapper and from ``B4FUnitRunner.__init__``.  This classmethod
        keeps its historical direct-call contract while still resolving and
        caching every declared hook once so execution cannot re-import it.
        """
        return bind_executor_config(
            executor_config, strict=False, require_manifest=True,
            require_probe=True)

    def _require_launch_executor_config(self) -> None:
        if self.bound_launch is None:
            raise B4FRunnerError(
                "executor_config is required for a launch unit "
                "(proposer_manifest and environment refusal producer)")
        _validate_bound_launch_requirements(
            self.bound_launch, require_manifest=True, require_probe=True)

    def _arm_order(self) -> list[str]:
        if self.roster_row is None:
            return ["K", "P", "L", "X"]
        arms = list(self.roster_row.get("arm_order") or [])
        if sorted(arms) != ["K", "L", "P", "X"]:
            raise B4FRunnerError("roster_row.arm_order must be a permutation of K/P/L/X")
        return arms

    def _default_stop_hook(self, unit_id: str, reason: str) -> dict[str, Any]:
        """Controlled bounded release of the active unit through bound callbacks."""
        result = G.bounded_release_callbacks(
            self.release_primary, self.release_fallback, unit_id, reason,
            timeout_s=G.RELEASE_CALL_BOUND_SECONDS)
        return {"unit_id": unit_id, "reason": reason, **result}

    def _bounded_release_unit(self, reason: str, *,
                              timeout_s: float | None = None) -> dict[str, Any]:
        if self._release_confirmed and self._release_results:
            return self._release_results[-1]
        result = G.bounded_release_callbacks(
            self.release_primary, self.release_fallback, self.unit_id, reason,
            timeout_s=(G.RELEASE_CALL_BOUND_SECONDS if timeout_s is None
                       else max(0.0, float(timeout_s))))
        self._release_results.append(result)
        if result.get("released"):
            self._release_confirmed = True
            if self.lane is not None and self.lane.uuid is not None:
                # add. 80 C1: journal the confirmed release, then drop the lease entry. A failure
                # here leaves the entry in place, so the card stays busy for every lane (fail-closed).
                try:
                    self.lane.release(self.unit_id, result)
                except Exception as exc:
                    result = dict(result, lane_release_error=f"{type(exc).__name__}: {exc}")
                    self._release_results[-1] = result
        return result

    def abort_active_unit(self, reason: str) -> dict[str, Any]:
        """Persist STOP, release the card within bound, and clear an active unit.

        An unconfirmed release keeps the poller alive, the unit unsettled and
        ``active`` in place.  A confirmed admission-failure receipt records the
        explicit zero-exposure proof needed for the single recovery allowance.
        """
        active = self.budget.state.get("active")
        if active is None:
            self.admitted = False
            return {"released": False, "settled": None, "active": None}
        self.budget.persist_stop_before_release(self.unit_id, reason)
        release = self._bounded_release_unit(reason)
        if not release.get("released"):
            bound = self.budget.mark_release_unconfirmed(self.unit_id, release)
            return {
                "released": False, "settled": None,
                "accounting_version": self.accounting_version,   # add. 140 F2
                "release_result": release,
                "charge_bound": bound,
                "poller_alive": bool(self.budget.deadman is not None
                                     and self.budget.deadman.armed),
                "active": active,
            }
        evidence: dict[str, Any] = {
            "admission_failed": True, "abort_reason": reason,
            "release_result": release,
            # add. 140 F2: recorded in every settlement (the abort's charge is unchanged under either version)
            "accounting_version": self.accounting_version,
        }
        if "admission_failed" in str(reason):
            evidence.update({
                "receipt_kind": "zero_exposure_admission_failure_receipt",
                "completed_arms": [],
                "outcome": None,
                "scientific_outcome_assigned": False,
                "zero_exposure": {
                    "proposer_requests": 0,
                    "sidecar_requests": 0,
                    "campaign_ledger_records": 0,
                    "data_reads": 0,
                    "audit_reads": 0,
                    "no_proposer_request": True,
                    "no_sidecar_request": True,
                    "no_campaign_ledger_record": True,
                    "no_data_read": True,
                    "no_audit_read": True,
                },
            })
        record = self.budget.settle(
            self.unit_id, actual_card_seconds=0.0, status="stopped",
            evidence=evidence)
        self.admitted = False
        self._release_confirmed = False
        if self.attempt_root.exists():
            self._write_unit_terminal(record)
            self.terminal = record
        return {"released": True, "settled": record,
                "release_result": release,
                "poller_alive": bool(self.budget.deadman is not None
                                     and self.budget.deadman.armed)}

    def _now(self, now: float | None) -> float:
        return float(self.clock()) if now is None else float(now)

    def _telemetry(self) -> dict[str, Any]:
        if self.telemetry_probe is not None:
            sample = dict(self.telemetry_probe())
            return {
                "now": float(sample.get("now", self.clock())),
                "observed_card_seconds": sample.get("observed_card_seconds"),
                "last_telemetry_at": sample.get("last_telemetry_at"),
            }
        now = float(self.clock())
        active = self.budget.state.get("active")
        if active is None:
            return {"now": now, "observed_card_seconds": None, "last_telemetry_at": None}
        started = float(active.get("started_at", now))
        # One held card: held card-seconds equal elapsed wall seconds on the card.
        return {"now": now, "observed_card_seconds": max(0.0, now - started),
                "last_telemetry_at": now}

    def admit(self, *, host_free_bytes: Mapping[str, int],
              host_free_entries: Mapping[str, int], retained_bytes: int = 0,
              retained_entries: int = 0, further_attempt: bool = False,
              now: float | None = None,
              acquired_at: float | None = None,
              projected_gpu_h: float = G.U_MAX_GPU_H,
              copy_host: str | None = None,
              copy_free_bytes: int | None = None,
              copy_free_entries: int | None = None) -> dict[str, Any]:
        """Reconcile ledger, check budgets/storage, admit (dead-man on), create root."""
        if self.admitted:
            raise B4FRunnerError("unit already admitted")
        if self.host not in host_free_bytes or self.host not in host_free_entries:
            raise B4FRunnerError("host free bytes/entries for the target host are required")
        acquisition_now = self._now(acquired_at if acquired_at is not None else now)
        # Call site 0: cumulative ledger S and recovery eligibility before any admission.
        roots = []
        if self.launch_root is not None:
            roots.append(self.launch_root)
        roots.append(str(self.attempt_root.parent))
        ledger = self.budget.reconcile_attempt_directories(
            roots, exclude_paths=(self.attempt_root,))
        if not ledger.get("reconciled"):
            self.admission_refusal = {"stage": "budget_admission",
                                      "reason": "ledger_unreconciled_or_ambiguous",
                                      "detail": ledger}
            raise G.B4FBudgetStop("ledger_unreconciled_or_ambiguous")
        entries = list(self.budget.state.get("ledger_entries") or [])
        recovery = self.budget.check_recovery_eligibility(self.unit_id, self.attempt_id, entries)
        if not recovery["allow"]:
            self.budget.state["stopped"] = True
            self.budget.state["stop_reason"] = "budget_stop_recovery_refused_" + recovery["reason"]
            self.budget._event("budget_stop_recovery_refused",
                               unit_id=self.unit_id, attempt_id=self.attempt_id,
                               reason=recovery["reason"])
            self.admission_refusal = {"stage": "budget_admission",
                                      "reason": self.budget.state["stop_reason"]}
            raise G.B4FBudgetStop(self.budget.state["stop_reason"])
        try:
            self.budget.require_admissible(self.unit_id, projected_gpu_h)
        except G.B4FBudgetStop as exc:
            self.admission_refusal = {"stage": "budget_admission", "reason": str(exc)}
            raise
        # Direct runner callers without an explicit copy volume still check the
        # actual volume twice; the HTCondor wrapper requires explicit copy fields.
        if copy_host is None:
            copy_host = self.host
            copy_free_bytes = int(host_free_bytes[self.host])
            copy_free_entries = int(host_free_entries[self.host])
        # Call site 1: storage base-admission and pre-attempt checks before any start.
        base = self.storage.base_admission_check(self.unit_id, host_free_bytes, host_free_entries)
        pre = self.storage.pre_attempt_check(
            self.attempt_id, host=self.host,
            free_bytes=int(host_free_bytes[self.host]),
            free_entries=int(host_free_entries[self.host]),
            retained_bytes=int(retained_bytes), retained_entries=int(retained_entries),
            further_attempt=bool(further_attempt),
            copy_host=copy_host, copy_free_bytes=copy_free_bytes,
            copy_free_entries=copy_free_entries)
        if not base["allow"]:
            self.admission_refusal = {"stage": "storage_base_admission", "decision": base}
            raise G.B4FStorageStop("storage_stop_base_admission_space")
        if not pre["allow"]:
            self.admission_refusal = {"stage": "storage_pre_attempt", "decision": pre}
            raise G.B4FStorageStop("storage_stop_pre_attempt_space")
        # Call site 2: budget admission; this starts the independent dead-man timer
        # with the job/acquisition start time (staging included in U_max).
        try:
            ladder_ceiling = self.ladder_ceiling(acquisition_now)
            if ladder_ceiling is not None and projected_gpu_h == G.U_MAX_GPU_H:
                projected_gpu_h = ladder_ceiling.ceiling_gpu_h
            active = self.budget.admit(
                self.unit_id, [self.card], acquisition_now,
                projected_gpu_h=projected_gpu_h, ladder=ladder_ceiling,
                evidence={"attempt_id": self.attempt_id, "host": self.host,
                          "card": self.card, "acquired_at": acquisition_now,
                          "job_started_at": acquisition_now,
                          "storage_base": base["event"],
                          "storage_pre_attempt": pre["event"],
                          # add. 140 F2: the version is in the durable admission, so a recovery by the
                          # surviving controller (BudgetGuard.recover_dead_unit) records it without the runner.
                          "accounting_version": self.accounting_version})
        except G.B4FBudgetStop as exc:
            self.admission_refusal = {"stage": "budget_admission", "reason": str(exc)}
            raise
        self.admitted = True
        self._release_confirmed = False
        self._release_results = []
        try:
            self.attempt_root.mkdir(parents=True, exist_ok=False)
            self.consumers = CS.B4FConsumerBoundary(
                admission_unit_id=self.unit_id, attempt_id=self.attempt_id,
                unit_root=self.attempt_root, policy=self.path_policy,
                prior_unit_roots=self.prior_unit_roots,
                prior_audit_roots=self.prior_audit_roots,
                baseline_expected_sha256=self.baseline_expected_sha256)
            consumer_roots = self.consumers.prepare_roots()
            receipt = {
                "schema": "b4f_unit_admission/v1",
                "unit_id": self.unit_id, "attempt_id": self.attempt_id, "host": self.host,
                "card": self.card, "launch_root": self.launch_root,
                "acquired_at": acquisition_now,
                "storage_base": base, "storage_pre_attempt": pre,
                "budget_active": active,
                "budget_snapshot": self.budget.snapshot(),
                "deadman_started": self.budget.deadman is not None,
                "consumer_roots": {k: str(v) for k, v in consumer_roots.items()},
                "isolation_key": ["admission_unit_id", "campaign_id", "attempt_id"],
            }
            _atomic_json(self.attempt_root / "admission.json", receipt)
            return receipt
        except BaseException:
            # Admission armed the dead-man and may hold the card: persist STOP,
            # bound the release, clear active and stop the poller before raising.
            try:
                self.abort_active_unit("admission_failed_after_deadman_start")
            except Exception:
                pass
            raise

    # ---- add. 142 Q3 same-attempt re-entry (INACTIVE: no launch path pauses or resumes) ----
    def segment_runtime(self) -> dict[str, Any]:
        """The runtime a paused start must resume on: original host, card and attempt, the bound launch
        (configs and hook identities) and the guard/runner code. Recorded in the pause's guard record."""
        here = Path(__file__)
        return {"unit_id": self.unit_id, "attempt_id": self.attempt_id, "host": self.host, "card": self.card,
                "arm_order": list(self.arm_order), "accounting_version": self.accounting_version,
                "exclusive_path": self.exclusive_path,
                "bound_launch_sha256": (None if self.bound_launch is None
                                        else _config_sha256(self.bound_launch.snapshot())),
                "code_sha256": {"b4f_runner": _sha256_file(here),
                                "b4f_guards": _sha256_file(here.with_name("b4f_guards.py"))}}

    def admit_segment(self, *, generation: int, checkpoint_sha256: str, completion_need_card_s: float,
                      host_free_bytes: Mapping[str, int], host_free_entries: Mapping[str, int],
                      carried_check_card_s: float | None = None, retained_bytes: int = 0,
                      retained_entries: int = 0, now: float | None = None,
                      acquired_at: float | None = None) -> dict[str, Any]:
        """Re-enter a paused start as segment ``generation`` of the SAME attempt (Science checkpoint ruling Q3,
        I2/I5; add. 142 step 3). Resumes only the next uncommitted decision, on the original card and runtime:
        no replay, no new attempt, no route switch.

        Before the claim (a refusal leaves the start open and untouched): not admitted, the original admission
        receipt matches this unit/attempt/host/card, the guard has the open start, the runtime equals the one
        recorded at the last pause, no unit is active, the ledger reconciles with this start counted as an open
        segmented start at the digests the guard holds, and the storage checks pass.
        The claim: ``segments/<generation>/`` created with ``exist_ok=False`` (one claimant; a second resume of
        one generation is a duplicate), then the controller journal's ``segment_resumed`` (duplicate refuses).
        After the claim, a refused segment admission (carried allowance, original-span ladder re-based to now,
        original F, completion and hand-back need, any STOP) settles the start STOPPED with the first
        ``unit_stop`` cause (Q7): one terminal disposition, never interrupted, never retried.

        Q6 (one cross-route registry and admission ledger) is not here: it waits for Local's ``b4f_ownership``
        fixes (add. 141 M3-M5). The per-generation directory claim is a single-filesystem claim only."""
        if self.admitted:
            raise B4FRunnerError("unit already admitted")
        if self.host not in host_free_bytes or self.host not in host_free_entries:
            raise B4FRunnerError("host free bytes/entries for the target host are required")
        if type(generation) is not int or generation < 2:
            raise B4FRunnerError("a resumed segment has generation >= 2")
        try:
            original = json.loads((self.attempt_root / "admission.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise B4FRunnerError("the original admission receipt is missing or unreadable") from exc
        for key in ("unit_id", "attempt_id", "host", "card"):
            if str(original.get(key)) != str(getattr(self, key)):
                raise B4FRunnerError(f"a segment resumes the original attempt: {key} differs")
        entry = (self.budget.state.get("open_starts") or {}).get(self.unit_id)
        if entry is None:
            raise B4FRunnerError("no paused segment of this start in the guard")
        if (self.attempt_root / "terminal.json").exists():
            raise B4FRunnerError("the start already has its terminal settlement")
        paused = [u for u in self.budget.state.get("units") or []
                  if u.get("unit_id") == self.unit_id and u.get("status") == "paused"]
        if not paused or (paused[-1].get("evidence") or {}).get("segment_runtime") != self.segment_runtime():
            raise B4FRunnerError("a segment resumes on the runtime recorded at its pause")
        if self.budget.state.get("active") is not None:
            raise B4FRunnerError("another unit is active")
        roots = []
        if self.launch_root is not None:
            roots.append(self.launch_root)
        roots.append(str(self.attempt_root.parent))
        ledger = self.budget.reconcile_attempt_directories(roots)
        own = [e for e in self.budget.state.get("ledger_entries") or []
               if e.get("attempt_id") == self.attempt_id] if ledger.get("reconciled") else []
        if not ledger.get("reconciled") or len(own) != 1 or own[0].get("segment_sha256") != entry["segments"]:
            self.admission_refusal = {"stage": "segment_admission",
                                      "reason": "ledger_unreconciled_or_ambiguous", "detail": ledger}
            raise G.B4FBudgetStop("ledger_unreconciled_or_ambiguous")
        base = self.storage.base_admission_check(self.unit_id, host_free_bytes, host_free_entries)
        pre = self.storage.pre_attempt_check(
            self.attempt_id, host=self.host, free_bytes=int(host_free_bytes[self.host]),
            free_entries=int(host_free_entries[self.host]), retained_bytes=int(retained_bytes),
            retained_entries=int(retained_entries), further_attempt=False, copy_host=self.host,
            copy_free_bytes=int(host_free_bytes[self.host]), copy_free_entries=int(host_free_entries[self.host]))
        if not base["allow"] or not pre["allow"]:
            self.admission_refusal = {"stage": "segment_storage", "base": base, "pre": pre}
            raise G.B4FStorageStop("storage_stop_segment_admission_space")
        seg_root = self.attempt_root / "segments" / f"{generation:03d}"
        try:
            seg_root.mkdir(parents=False, exist_ok=False)
        except FileExistsError as exc:
            raise B4FRunnerError(f"duplicate resume of segment generation {generation}") from exc
        except FileNotFoundError as exc:
            raise B4FRunnerError("the start has no segment records") from exc
        if self.controller_link is not None:
            self.controller_link.segment_resumed(generation, checkpoint_sha256)
        acquisition_now = self._now(acquired_at if acquired_at is not None else now)
        try:
            # the ladder ceiling of the ORIGINAL span, re-based to now: waiting consumes its absolute slack
            ladder_ceiling = self.ladder_ceiling(acquisition_now)
            active = self.budget.admit_segment(
                self.unit_id, [self.card], acquisition_now, generation=generation,
                checkpoint_sha256=checkpoint_sha256, completion_need_card_s=completion_need_card_s,
                carried_check_card_s=carried_check_card_s, ladder=ladder_ceiling,
                evidence={"attempt_id": self.attempt_id, "host": self.host, "card": self.card,
                          "acquired_at": acquisition_now, "segment_generation": generation,
                          "checkpoint_sha256": checkpoint_sha256, "storage_base": base["event"],
                          "storage_pre_attempt": pre["event"], "accounting_version": self.accounting_version})
        except G.B4FBudgetStop as exc:
            cause = "segment_reentry_refused"
            record = self.budget.stop_open_start(
                self.unit_id, cause=cause, generation=generation,
                evidence={"recovery_cause": str(exc), "checkpoint_sha256": checkpoint_sha256,
                          "accounting_version": self.accounting_version})
            from r1.c3 import b4f_durable as DU
            DU.atomic_json_durable(seg_root / "refusal.json", {"generation": generation, "reason": str(exc)})
            self._write_unit_terminal(record)
            self.terminal = record
            self._link_stop(cause)
            self.admission_refusal = {"stage": "segment_admission", "reason": str(exc), "settled": "stopped"}
            raise
        self.admitted = True
        self._release_confirmed = False
        self._release_results = []
        try:
            self.consumers = CS.B4FConsumerBoundary(
                admission_unit_id=self.unit_id, attempt_id=self.attempt_id,
                unit_root=self.attempt_root, policy=self.path_policy,
                prior_unit_roots=self.prior_unit_roots, prior_audit_roots=self.prior_audit_roots,
                baseline_expected_sha256=self.baseline_expected_sha256)
            consumer_roots = self.consumers.prepare_roots()
            receipt = {
                "schema": "b4f_segment_admission/v1", "unit_id": self.unit_id, "attempt_id": self.attempt_id,
                "host": self.host, "card": self.card, "generation": generation,
                "checkpoint_sha256": checkpoint_sha256, "acquired_at": acquisition_now,
                "segment": active.get("segment"), "carried": active.get("carried"),
                "deadline_card_seconds": G.B4FBudgetGuard._deadline_card_seconds(active),
                "charge_bound_card_seconds": G.B4FBudgetGuard._charge_bound_card_seconds(active),
                "segment_runtime": self.segment_runtime(), "ledger": ledger,
                "storage_base": base, "storage_pre_attempt": pre, "budget_active": active,
                "consumer_roots": {k: str(v) for k, v in consumer_roots.items()},
                "registry": "Q6 pending (Local b4f_ownership M3-M5)"}
            from r1.c3 import b4f_durable as DU
            DU.atomic_json_durable(seg_root / "admission.json", receipt)
            return receipt
        except BaseException:
            # the guard holds the segment: settle the start stopped (the reason avoids the zero-exposure path)
            try:
                self.abort_active_unit("segment_setup_error_after_deadman_start")
            except Exception:
                pass
            raise

    def heartbeat(self, *, now: float | None = None, observed_card_seconds: float | None = None,
                  last_telemetry_at: float | None = None,
                  stop_hook: Callable[[str, str], Mapping[str, Any] | None] | None = None) -> dict[str, Any]:
        """One watchdog tick on held card-seconds; refreshes the dead-man heartbeat."""
        if not self.admitted:
            return {"action": "none", "reason": "not_admitted"}
        with self._lock:
            result = self.budget.watchdog(
                self._now(now), observed_card_seconds=observed_card_seconds,
                last_telemetry_at=last_telemetry_at,
                stop_hook=stop_hook or self.stop_hook)
        if result.get("action") == "budget_stop":
            self._stop_reason = str(result.get("reason") or "budget_stop")
            self._stop_event.set()
            if self.controller_link is not None:
                self.controller_link.unit_stop(self._stop_reason)
        return result

    def heartbeat_once(self, stop_hook: Callable[[str, str], Mapping[str, Any] | None] | None = None) -> dict[str, Any]:
        sample = self._telemetry()
        return self.heartbeat(now=sample["now"],
                              observed_card_seconds=sample["observed_card_seconds"],
                              last_telemetry_at=sample["last_telemetry_at"],
                              stop_hook=stop_hook)

    def start_monitor(self, interval_s: float = 5.0) -> None:
        """Start the runner's own heartbeat/watchdog loop (wrapper may instead drive it)."""
        if self._monitor_thread is not None and self._monitor_thread.is_alive():
            return
        self._monitor_stop.clear()

        def loop() -> None:
            while not self._monitor_stop.is_set():
                if not self.admitted:
                    break
                try:
                    result = self.heartbeat_once()
                except Exception as exc:
                    self.error = f"{type(exc).__name__}: {exc}"
                    self._stop_event.set()
                    break
                if result.get("action") == "budget_stop":
                    break
                self._monitor_stop.wait(float(interval_s))

        self._monitor_thread = threading.Thread(target=loop, daemon=True)
        self._monitor_thread.start()

    def stop_monitor(self) -> None:
        self._monitor_stop.set()
        if self._monitor_thread is not None:
            self._monitor_thread.join(timeout=5.0)

    def execute(self, *, arm_executor: Callable[..., Any] | None = None,
                audit_executor: Callable[..., Any] | None = None) -> dict[str, Any]:
        """Run the four arm callbacks then the audit callback, and settle the unit."""
        if not self.admitted:
            raise B4FRunnerError("unit is not admitted")
        try:
            self._require_launch_executor_config()
        except B4FRunnerError:
            if self.budget.state.get("active") is not None:
                try:
                    self.abort_active_unit("missing_or_invalid_executor_config")
                except Exception:
                    pass
            raise
        arm_fn = resolve_launch_hook(
            arm_executor, what="arm_executor", key="arm_executor",
            pinned_spec=PRODUCTION_ARM_EXECUTOR) or self.arm_executor
        audit_fn = resolve_launch_hook(
            audit_executor, what="audit_executor", key="audit_executor",
            pinned_spec=PRODUCTION_AUDIT_EXECUTOR) or self.audit_executor
        if arm_fn is None:
            raise B4FRunnerError("an arm_executor is required (no campaign launch from this draft)")
        # Call site for addendum 32 item 3 / addendum 34a B1: before any
        # order-0 campaign, run the pre-campaign loaded-weight gate (separate
        # from the blind checkpoint).  Only an explicit integer order >= 1 may
        # skip the gate; a missing, mistyped or unknown order refuses/STOPs
        # before any arm campaign can run.
        order_status = self._roster_order_status()
        if order_status in ("zero", "missing", "invalid"):
            try:
                if order_status == "zero":
                    self.weight_gate_result = self.pre_campaign_weight_gate()
                else:
                    self.weight_gate.check_order_zero(
                        roster_row=self.roster_row, arm_pins=None,
                        refit_receipts=None, routing_table=None,
                        published_digests=None, now=self._now(None))
            except G.B4FWeightGateStop as exc:
                self.weight_gate_result = {
                    "schema": G.WEIGHT_GATE_SCHEMA, "checked": True, "passed": False,
                    "stopped": True, "stop_reason": str(exc),
                    "separate_from_blind_checkpoint": True,
                    "blind_checkpoint": False,
                }
                self._stop_reason = f"pre_campaign_weight_gate_stop: {exc}"
                self._stop_event.set()
        error: str | None = None
        complete_arms: list[str] = []
        invalid_arms = []
        if self.consumers is not None:
            self.consumers.terminal_seals = {}
        audit_unit_open = False
        audit_result = None
        audit_settled = False
        link = self.controller_link
        self._invalid_arm_scopes = []
        if link is not None:
            link.begin(self.arm_order)
            if self._stop_reason is not None:
                link.unit_stop(self._stop_reason)
        try:
            for index, arm in enumerate(self.arm_order):
                if self._stop_event.is_set() or self.budget.state["stopped"]:
                    break
                if self._link_check("before_arm"):
                    break
                hb = self.heartbeat_once()
                if hb.get("action") == "budget_stop":
                    break
                campaign_id = f"b4f:{arm}:{self.unit_id}"
                limits = (self.consumers.campaign_limits(arm)
                          if self.consumers is not None else None)
                if self.lane is not None:
                    self.lane.campaign_start(campaign_id)  # journaled before the campaign runs
                result = arm_fn(campaign_id=campaign_id, arm=arm, index=index,
                       attempt_id=self.attempt_id, consumers=self.consumers,
                       limits=limits, refit_guard=self.refit_guard,
                       executor_config=self.executor_config)
                if not isinstance(result, Mapping) and getattr(arm_fn, "__module__", "") == "r1.c3.b4f_executor":
                    raise B4FRunnerError("production arm returned no terminal")
                if isinstance(result, Mapping):
                    from r1.c3 import b4f_analysis as analysis
                    term = dict(result)
                    term.pop("terminal_path", None)
                    eligible = analysis.eligible_terminal(term, self.unit_id, arm, self.attempt_id,
                                                          term.get("final_snapshot_sha256"))
                    if link is not None:
                        # add. 128: the arm's seal is durable when the arm ends, before anything else runs.
                        link.arm_seal(arm, analysis.terminal_digest(term), status=term.get("status"),
                                      stop_class=term.get("stop_class"), eligible=bool(eligible))
                        if not eligible:
                            # D19: a service loss stays arm scope only with demonstrated isolation.
                            from r1.c3 import b4f_controller as BCX  # noqa: PLC0415 - no import cycle
                            cause = _arm_cause(term)
                            detail = {"status": term.get("status"), "stop_class": term.get("stop_class"),
                                      "service_isolation_verified":
                                          term.get("service_isolation_verified") is True}
                            link.arm_incident(arm, cause, **detail)
                            scope = BCX.incident_scope(cause, detail)
                            self._invalid_arm_scopes.append(scope)
                            if scope != "arm":
                                # add. 130 C7: a unit- or span-scope arm cause stops the unit at once (STOP
                                # persisted before release; no further arm or audit on a start that is cut).
                                self._link_stop(cause)
                    if not eligible:
                        invalid_arms.append(campaign_id)
                        continue
                    self.consumers.terminal_seals[arm] = analysis.terminal_digest(term)
                complete_arms.append(campaign_id)
            if (not self._stop_event.is_set() and not self.budget.state["stopped"] and audit_fn is not None
                    and not self._link_check("before_audit")):
                hb = self.heartbeat_once()
                if hb.get("action") != "budget_stop":
                    self.admit_audit_unit()
                    audit_unit_open = True
                    audit_limits = (self.consumers.campaign_limits("K")
                                    if self.consumers is not None else None)
                    audit_fit_cb = self.charge_audit_fit
                    if link is not None:
                        link.audit_begin()
                        audit_fit_cb = self._link_audit_fit()
                    audit_result = audit_fn(
                        unit_id=self.unit_id, attempt_id=self.attempt_id,
                        attempt_root=self.attempt_root, consumers=self.consumers,
                        audit_fit=audit_fit_cb, limits=audit_limits,
                        executor_config=self.executor_config)
                    if link is not None:
                        # A stop that fired during or after the last fit is still a unit stop: the
                        # settlement records it and the start is not scored (no early exit needed here).
                        if self._stop_event.is_set() or self.budget.state.get("stopped"):
                            self._link_stop(self._stop_cause())
                        elif not (isinstance(audit_result, Mapping)
                                  and audit_result.get("status") == "environment_refusal"):
                            link.audit_complete(audit_result.get("audit_start_sha256")
                                                if isinstance(audit_result, Mapping) else None,
                                                fits=audit_fit_cb.fits["n"])
                    # The audit executor charges the durable B4FAuditGuard through
                    # the audit_fit callback before every fit; do not charge again.
                    if (isinstance(audit_result, Mapping)
                            and audit_result.get("status") == "environment_refusal"):
                        self.settle_audit_unit(status="environment_refusal")
                        self._stop_reason = "audit_environment_refusal"
                        self._stop_event.set()
                    else:
                        self.settle_audit_unit(status="complete")
                    audit_settled = True
                    audit_unit_open = False
        except BaseException as exc:  # preserve evidence, settle interrupted, re-raise after
            error = f"{type(exc).__name__}: {exc}"
            self.error = error
            if audit_unit_open and not audit_settled:
                try:
                    unit = (self.audit_guard.state.get("units") or {}).get(self.attempt_id) or {}
                    zero_fits = not (unit.get("fits") or [])
                    if isinstance(exc, G.B4FEnvironmentRefusal) and zero_fits:
                        self.settle_audit_unit(status="environment_refusal")
                        self._stop_reason = "audit_environment_refusal"
                    else:
                        self.settle_audit_unit(status="interrupted")
                except Exception:
                    pass
        stopped = bool(self._stop_event.is_set() or self.budget.state["stopped"])
        status = "stopped" if stopped else ("interrupted" if error is not None else "complete")
        if invalid_arms and status == "complete":
            status = "interrupted"
        if link is not None and stopped:
            link.unit_stop(self._stop_cause())
        # add. 130 C7: the isolated-failure exemption covers only arm-scope causes (every ineligible arm).
        self._isolated_only = bool(invalid_arms and error is None and not stopped
                                   and len(self._invalid_arm_scopes) == len(invalid_arms)
                                   and all(s == "arm" for s in self._invalid_arm_scopes))
        sample = self._telemetry()
        started = (self.budget.state.get("active") or {}).get("started_at")
        observed = sample.get("observed_card_seconds")
        if observed is None and started is not None:
            observed = max(0.0, float(sample["now"]) - float(started))
        record = self.settle(status=status, actual_card_seconds=observed,
                             evidence={"attempt_id": self.attempt_id,
                                       "audit_start_sha256": (audit_result.get("audit_start_sha256")
                                                              if isinstance(audit_result, Mapping) else None),
                                       "completed_arms": complete_arms, "invalid_arms": invalid_arms,
                                       "terminal_seals": getattr(self.consumers, "terminal_seals", {}),
                                       "error": error,
                                       "stop_reason": self._stop_reason,
                                       # add. 128 (D16): the first stop cause, never overwritten.
                                       "first_stop_reason": self.budget.state.get("first_stop_reason"),
                                       "weight_gate": self.weight_gate_result,
                                       "telemetry": sample})
        record["error"] = error
        record["completed_arms"] = complete_arms
        if record.get("settled") is None and "charged_card_seconds" not in record:
            self.terminal = record
            raise B4FRunnerError(
                "lease release unconfirmed; unit remains unsettled and active")
        if "charged_card_seconds" in record and self.attempt_root.exists():
            self._write_unit_terminal(record)
        if link is not None and "charged_card_seconds" in record:
            link.settlement(record)
        self.terminal = record
        if error is not None:
            raise B4FRunnerError(error)
        return record

    def settle(self, *, status: str = "complete", actual_card_seconds: float | None = None,
               outcome: Any = None,
               evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        # Call site 3: persist STOP (when interrupted/stopped), confirm bounded
        # release of the card/lease, and only then stop the dead-man and settle.
        ev_in = evidence if isinstance(evidence, Mapping) else {}
        if status == "interrupted" and any(ev_in.get(k) for k in ("checkpoint_refusal", "recovery_cause")):
            # add. 142 Q7 (Local -83 R-M1): ``interrupted`` keeps earlier arms scorable; a checkpoint refusal or a
            # failed recovery is a unit stop with its first cause, never an isolated-arm settlement.
            raise B4FRunnerError("a checkpoint refusal or failed recovery settles stopped, never interrupted")
        if status == "paused":
            # add. 142 Q5 (INACTIVE: no launch path pauses): charged through the confirmed release (T1), so only
            # under accounting v2-t1; a stopped unit never pauses (the guard also refuses an unclean pause).
            if self.accounting_version != ACCOUNTING_V2_T1:
                raise B4FRunnerError("a pause charges through the confirmed release (accounting v2-t1 only)")
            if self.budget.state.get("stopped") or self._stop_event.is_set():
                raise B4FRunnerError("a stopped unit cannot pause")
        if self.budget.state.get("active") is not None:
            # add. 128 (controller path only): a unit "interrupted" solely by isolated arm failures, with
            # no error and no stop, is not a unit STOP; its arms stay missing and the campaign continues.
            isolated_only = bool(self.controller_link is not None and getattr(self, "_isolated_only", False)
                                 and status == "interrupted" and not self.budget.state.get("stopped"))
            if (status in {"stopped", "interrupted"} or self.budget.state.get("stopped")) and not isolated_only:
                if not self.budget.state.get("stopped"):
                    self.budget.persist_stop_before_release(self.unit_id, status)
            release = self._bounded_release_unit(status)
            if not release.get("released"):
                bound = self.budget.mark_release_unconfirmed(self.unit_id, release)
                record = {"unit_id": self.unit_id, "status": status,
                          "released": False, "settled": None,
                          "accounting_version": self.accounting_version,
                          "release_result": release,
                          "charge_bound": bound,
                          "charge_bound_card_seconds": bound["charge_bound_card_seconds"],
                          "scheduler_hard_limit_s": bound["scheduler_hard_limit_s"],
                          "scheduler_job_limit_s": bound["scheduler_job_limit_s"],
                          "ledger_charged_to_hard_bound_gpu_h": bound["charge_bound_gpu_h"],
                          "S_gpu_h": bound["S_gpu_h"],
                          "poller_alive": bool(self.budget.deadman is not None and
                                               self.budget.deadman.armed),
                          "scientific_outcome_assigned": False, "outcome": None}
                self.terminal = record
                return record
            merged_evidence = dict(evidence if evidence is not None else {})
            merged_evidence["release_result"] = release
            merged_evidence["accounting_version"] = self.accounting_version
            if status == "paused":
                # add. 142 Q3: the runtime the next segment must resume on, kept in the guard's own record
                merged_evidence["segment_runtime"] = self.segment_runtime()
            if self.accounting_version == ACCOUNTING_V2_T1 and actual_card_seconds is not None:
                # add. 133 (Science checkpoint criteria item 8) and add. 138 (clock-map ruling T1): the release
                # is charged to the held-card clock. The caller's sample is taken before the release, so a clean
                # confirmed release is charged max(sample, cards x (confirmed release - started_at)). Both
                # values and the release evidence are kept in every case. Stopped, uncertain and unconfirmed
                # units keep their conservative charges in BudgetGuard.settle (never lowered here). The
                # 3,600 card-s watchdog deadline is not touched: a release running past it is charged, it does
                # not extend it. INACTIVE on the default path (v1) until an authorized change selects v2-t1.
                started = G._as_finite_float((self.budget.state.get("active") or {}).get("started_at"))
                if started is not None:
                    confirmed_at = self._now(None)
                    through = G.HELD_CARDS * max(0.0, confirmed_at - started)
                    sampled = float(actual_card_seconds)
                    merged_evidence["t1_release_charge"] = {
                        "sampled_card_seconds": sampled, "through_release_card_seconds": through,
                        "started_at": started, "release_confirmed_at": confirmed_at,
                        "charged_basis": "through_release" if through > sampled else "telemetry_sample"}
                    if through > sampled:
                        merged_evidence["charged_through_release"] = {
                            "sampled_card_seconds": sampled, "through_release": through}
                        actual_card_seconds = through
            record = self.budget.settle(
                self.unit_id, actual_card_seconds=actual_card_seconds, status=status,
                outcome=outcome, evidence=merged_evidence)
            self._release_confirmed = False
        else:
            record = self.budget.settle(
                self.unit_id, actual_card_seconds=actual_card_seconds, status=status,
                outcome=outcome, evidence=evidence)
        self.admitted = False
        if status == "paused":
            # add. 142 Q5: a segment is not terminal. No terminal.json (the start stays open); the immutable
            # segment record is written durably, never overwritten.
            self.paused_segment = record
            if self.attempt_root.exists():
                from r1.c3 import b4f_durable as DU
                seg_path = self.attempt_root / "segments" / f"paused-{int(record.get('generation', 1)):03d}.json"
                if seg_path.exists():
                    raise B4FRunnerError(f"segment record {seg_path.name} already exists (immutable)")
                seg_path.parent.mkdir(parents=True, exist_ok=True)
                DU.atomic_json_durable(seg_path, record)
            if self.controller_link is not None:
                self.controller_link.segment_paused(int(record.get("generation", 1)), str(record["segment_sha256"]))
            return record
        self.terminal = record
        if self.attempt_root.exists():
            self._write_unit_terminal(record)
        return record

    # ---- enforced refit/audit limits and loaded-weight gate call sites ----
    def _roster_order_status(self) -> str:
        if self.roster_row is None:
            return "missing"
        if not isinstance(self.roster_row, Mapping):
            return "invalid"
        order = self.roster_row.get("order")
        if type(order) is not int or order < 0:
            return "invalid"
        return "zero" if order == 0 else "skip"

    def _is_order_zero(self) -> bool:
        return self._roster_order_status() == "zero"

    def pre_campaign_weight_gate(self, now: float | None = None) -> dict[str, Any]:
        """Order-0 pre-campaign loaded-weight gate (not the blind checkpoint)."""
        if not self._is_order_zero():
            raise B4FRunnerError("pre-campaign loaded-weight gate applies only to roster order 0")
        inputs = dict(self.weight_gate_inputs or {})
        if "refit_receipts" not in inputs:
            receipts = {}
            for arm in ("K", "P"):
                receipt = self.refit_guard.terminal_receipt(arm)
                if receipt is not None:
                    receipts[arm] = receipt
            inputs["refit_receipts"] = receipts
        return self.weight_gate.check_order_zero(
            roster_row=self.roster_row, now=self._now(now), **inputs)

    def admit_refit(self, refit_id: str, now: float | None = None, *,
                    projected_gpu_h: float = 0.0,
                    recipe_sha256: str | None = None,
                    inputs_sha256: str | None = None) -> dict[str, Any]:
        return self.refit_guard.admit(
            refit_id, self._now(now), projected_gpu_h=projected_gpu_h,
            recipe_sha256=recipe_sha256, inputs_sha256=inputs_sha256)

    def settle_refit(self, refit_id: str, *, actual_gpu_h: float,
                     status: str = "complete",
                     weights_sha256: str | None = None) -> dict[str, Any]:
        return self.refit_guard.settle(
            refit_id, actual_gpu_h=actual_gpu_h, status=status,
            weights_sha256=weights_sha256)

    def admit_audit_unit(self, now: float | None = None, *,
                         seeds: list[int] | tuple[int, ...] | None = None) -> dict[str, Any]:
        self._require_launch_executor_config()
        if seeds is None and self.roster_row is not None:
            raw = self.roster_row.get("audit_seeds")
            if isinstance(raw, (list, tuple)):
                seeds = list(raw)
        return self.audit_guard.admit_unit(self.attempt_id, self._now(now), seeds=seeds)

    def charge_audit_fit(self, *, cpu_seconds: float) -> dict[str, Any]:
        try:
            return self.audit_guard.charge_fit(self.attempt_id, cpu_seconds=cpu_seconds)
        except G.B4FBudgetStop:
            # add. 130 C6: the audit guard's own STOP (cap overrun, fit caps, per-fit ceiling) is a unit
            # stop through settlement: recorded first (and journaled on the controller path), then raised.
            if self.audit_guard.state.get("stopped"):
                self._link_stop(str(self.audit_guard.state.get("stop_reason") or "audit_stop"))
            raise

    def settle_audit_unit(self, *, status: str = "complete") -> dict[str, Any]:
        return self.audit_guard.settle_unit(self.attempt_id, status=status)

    def clock_state(self) -> dict[str, Any]:
        """add. 133 (owner B4F-SEGMENT-20 item 3): read-only integration point for Local's decision-boundary
        checkpoint (tasks/local/20261220-83). Copies of the counters, charges, guard and STOP state, the
        allowances already consumed and the pending IDs. Nothing is reset, written or recomputed here, so a
        resume built on it cannot reset an allowance: the held-card clock keeps its admission instant and
        the ladder keeps t0, t_acq, F, B and B - A."""
        b = copy.deepcopy(self.budget.state)
        a = copy.deepcopy(self.audit_guard.state)
        active = b.get("active")
        now = self._now(None)
        held = None
        if active is not None and G._as_finite_float(active.get("started_at")) is not None:
            held = G.HELD_CARDS * max(0.0, now - float(active["started_at"]))
        audit_unit = (a.get("units") or {}).get(self.attempt_id)
        return {
            "schema": "b4f_runner_clock_state/v1", "unit_id": self.unit_id, "attempt_id": self.attempt_id,
            "now": now, "exclusive_path": self.exclusive_path, "accounting_version": self.accounting_version,
            "held_card": {"started_at": None if active is None else active.get("started_at"),
                          "wall_held_card_seconds": held,
                          "observed_card_seconds": None if active is None else active.get("observed_card_seconds"),
                          "deadline_card_seconds": (None if active is None
                                                    else G.B4FBudgetGuard._deadline_card_seconds(active)),
                          "ladder": None if active is None else active.get("ladder"),
                          "uncertain": None if active is None else bool(active.get("uncertain")),
                          "release_unconfirmed": None if active is None else bool(active.get("release_unconfirmed"))},
            "charges": {"spent_card_seconds": b.get("spent_card_seconds"),
                        "actual_spent_card_seconds": b.get("actual_spent_card_seconds"),
                        "unconfirmed_charge_card_seconds": b.get("unconfirmed_charge_card_seconds"),
                        "outstanding_reserved_gpu_h": b.get("outstanding_reserved_gpu_h"),
                        "audit_charged_cpu_h": a.get("charged_cpu_h"), "audit_actual_cpu_h": a.get("actual_cpu_h")},
            "stop": {"budget_stopped": bool(b.get("stopped")), "budget_stop_reason": b.get("stop_reason"),
                     "first_stop_reason": b.get("first_stop_reason"), "runner_stop_reason": self._stop_reason,
                     "audit_stopped": bool(a.get("stopped")), "audit_stop_reason": a.get("stop_reason")},
            "pending": {"active_unit_id": None if active is None else active.get("unit_id"),
                        "audit_unit": audit_unit,
                        "release_confirmed": bool(self._release_confirmed)},
        }

    def snapshot(self) -> dict[str, Any]:
        return {"unit_id": self.unit_id, "attempt_id": self.attempt_id,
                "host": self.host, "card": self.card, "admitted": self.admitted,
                "stop_reason": self._stop_reason, "error": self.error,
                "consumers": ({
                    "admission_unit_id": self.consumers.admission_unit_id,
                    "attempt_id": self.consumers.attempt_id,
                    "unit_root": str(self.consumers.unit_root),
                    "isolation_key": ["admission_unit_id", "campaign_id", "attempt_id"],
                    "campaigns": sorted(self.consumers._guards),
                } if self.consumers is not None else None),
                "refit_guard": self.refit_guard.snapshot(),
                "audit_guard": self.audit_guard.snapshot(),
                "weight_gate": self.weight_gate.snapshot(),
                "weight_gate_result": self.weight_gate_result,
                "budget": self.budget.snapshot(), "storage": self.storage.snapshot(),
                "deadman": self.budget.deadman.snapshot() if self.budget.deadman is not None else None,
                "terminal": self.terminal}
