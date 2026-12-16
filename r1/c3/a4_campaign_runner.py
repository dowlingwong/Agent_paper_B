"""Single-campaign §4A runner over the released D.3b campaign path (local/20261216-11, tier 2).

The runner is a thin wrapper around the released functions that produced D.3b:
``r1.c3.d3.adapter`` (manifest validation, pinned G2 constants, node preparation, node
context, proposer environment and ``proposer_id``, worker, budgets, event store and
``wrap``) and ``r1.c3.d3.campaign_chunk.run_chunk`` (G1 ``SnapshotRecorder``, keeps,
charged-run parity, ``final.json``, campaign/chunk summaries and ``SHA256SUMS``).

The released ``adapter.make_campaign_factory`` accepts no injected controller, so
``_make_a4_factory`` reproduces its factory body using the released helpers and replaces
only the controller with the F, X or L arm of ``r1.c3.a4_live_binding``.  The released
D.3 files are not edited.

One manifest pins one ``(start, arm)`` campaign attempt: the embedded ``d3`` block is a
valid ``r1_d3_campaign_manifest/v1`` validated unchanged by ``adapter.load_manifest``;
the ``a4`` block names the live arm, the paper code commit, the start and arm order, the
ten audit seeds (read by the pilot audit-plan builder, never chosen in code), the attempt
limit and the A5 sidecar / reduced-X pins.  The manifest digest, fresh attempt directory
with ``intent.json`` and ``terminal.json``, and infrastructure-STOP-only retry admission
are retained.  Starting the campaign or reading data remains an explicit operation of the
signed stage; this module creates no launch and opens no protected input.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

from r1.c3 import a4_live_binding as LB
from r1.c3.d3 import adapter as A
from r1.c3.d3.campaign_chunk import ChunkSpec, run_chunk
from r1.c3.d3.snapshots import SnapshotRecorder
from r1.c3.d3_sidecar import D3SidecarPrior, SidecarLost, SidecarPinMismatch
from r1.harness import harness_root

SCHEMA = "paperb_a4_campaign_manifest/v2"
INTENT_SCHEMA = "paperb_a4_campaign_intent/v2"
TERMINAL_SCHEMA = "paperb_a4_campaign_terminal/v2"
STAGE = "4a"
AUDIT_K = 10
SEARCH_RUN_LIMIT_S = 600.0
LIVE_ARMS = tuple(LB.LIVE_ARMS)  # ("F", "X", "L")
BINDING_ALIASES = {
    "prediction_ledger_sha256": ("prediction_ledger_sha256", "prediction_sha256", "forecast_ledger_sha256"),
    "x_model_sha256": ("x_model_sha256", "x_model_digest"),
    "donor_counts_sha256": ("donor_counts_sha256", "donor_count_report_sha256", "donor_report_sha256",
                            "donor_counts_digest"),
    "folds_sha256": ("folds_sha256", "folds_digest"),
    "seed_registry_sha256": ("seed_registry_sha256", "seed_registry_digest"),
    "shadow_diagnostics_sha256": ("shadow_diagnostics_sha256", "shadow_sha256",
                                  "shadow_diagnostics_digest"),
    "start_files_sha256": ("start_files_sha256", "start_files_digest"),
}
SCIENTIFIC_STOP_CLASSES = frozenset({
    "digest_or_pin_drift", "pin_drift", "digest_drift", "input_mismatch", "leakage",
    "fallback_share", "limit_hit", "missing_audit_seed", "budget_stop",
})
OPERATIONAL_STOP_CLASSES = frozenset({
    "operational", "service_lost", "transport_loss", "worker_environment",
})
INFRASTRUCTURE_RETRY_CAUSES = frozenset({
    "SidecarLost", "ProposerTransportLoss", "SidecarPinMismatch", "InfrastructureStop",
})


class WorkerLimitHit(BaseException):
    """A 600-second search-run limit hit; escapes the campaign's exception handling."""

    def __init__(self, message: str = "search run limit hit"):
        super().__init__(message)
        self.message = message


class BudgetStop(BaseException):
    """A synchronous hard-ceiling STOP before the next manager request/worker run."""

    def __init__(self, operation: str):
        super().__init__(operation)
        self.operation = operation


class ScienceStop(BaseException):
    """A scientific STOP that the harness exception handler must not swallow."""

    def __init__(self, stop_class: str, message: str = ""):
        super().__init__(message or stop_class)
        self.stop_class = stop_class
        self.message = message or stop_class


def validate_bindings(a4: Mapping[str, Any], *, arm: str, pins: Mapping[str, Any]) -> dict[str, str]:
    raw = a4.get("bindings")
    if not isinstance(raw, Mapping):
        raise RunnerError("a4.bindings is required (prediction, X model, donor counts, folds, "
                          "seed registry, shadow diagnostics, start files)")
    out: dict[str, str] = {}
    for canonical, aliases in BINDING_ALIASES.items():
        value = None
        for key in aliases:
            if key in raw:
                value = raw[key]
                break
        out[canonical] = _hex(value, f"a4.bindings.{canonical}")
    if arm in ("F", "X"):
        xm = pins.get("x_model")
        if isinstance(xm, Mapping) and out["x_model_sha256"] != xm.get("sha256"):
            raise RunnerError("a4.bindings.x_model_sha256 differs from a4.pins.x_model.sha256")
    return out


def classify_stop_class(error: Any, exception: BaseException | None = None) -> str:
    if isinstance(exception, ScienceStop):
        return exception.stop_class
    if isinstance(exception, WorkerLimitHit):
        return "limit_hit"
    text = str(error or "")
    low = text.lower()
    if any(token in low for token in ("digest", "pin", "sha256", "checksum")):
        return "digest_or_pin_drift"
    if "fallback" in low:
        return "fallback_share"
    if "leak" in low:
        return "leakage"
    if "audit_seed" in low or "audit seed" in low:
        return "missing_audit_seed"
    if "differ" in low or "mismatch" in low or "input" in low and "change" in low:
        return "input_mismatch"
    if "timeout" in low or "timed out" in low or "limit hit" in low or "limit" in low:
        return "limit_hit"
    if any(token in low for token in ("sidecarlost", "proposertransportloss", "transport")):
        return "service_lost"
    if "worker_environment" in low or "environment" in low:
        return "worker_environment"
    return "operational"


def _is_limit_result(result: Any) -> bool:
    if result is None:
        return False
    message = str(getattr(result, "failure_message", "") or "")
    low = message.lower()
    if "timed out" in low or "timeout" in low:
        return True
    return False


def _write_private_error(out: Path, cdir: Path | None, text: str) -> str | None:
    target = (cdir / "error_private.txt") if cdir is not None and cdir.is_dir() else (out / "error_private.txt")
    try:
        raw = (text or "").encode("utf-8")
        fd = os.open(target, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            os.write(fd, raw)
            os.fsync(fd)
        finally:
            os.close(fd)
        return str(target)
    except OSError:
        return None


class BudgetGuard:
    """Track actual in-campaign use and stop synchronously before the next operation."""

    def __init__(self, limits: Mapping[str, Any] | None, attempt: int,
                 prior_usage: Mapping[str, Any] | None = None):
        s = "first" if int(attempt) == 1 else "retry"
        limits = limits or {}
        prior = prior_usage or {}
        self.max_runs = limits.get(f"charged_runs_{s}", limits.get("charged_runs_first"))
        self.max_requests = limits.get(f"manager_requests_{s}", limits.get("manager_requests_first"))
        self.max_hours = limits.get(f"pair_hours_{s}", limits.get("pair_hours_first"))
        self.runs = int(prior.get(f"charged_runs_{s}", prior.get("charged_runs", 0)) or 0)
        self.requests = int(prior.get(f"manager_requests_{s}", prior.get("manager_requests", 0)) or 0)
        self.prior_hours = float(prior.get(f"pair_hours_{s}", prior.get("pair_hours", 0.0)) or 0.0)
        self.started = time.monotonic()
        self.last_operation_s = 0.0
        self.enabled = bool(limits)

    def elapsed_hours(self) -> float:
        return self.prior_hours + (time.monotonic() - self.started) / 3600.0

    def check(self, operation: str) -> None:
        if not self.enabled:
            return
        if self.max_requests is not None and operation == "manager_request":
            if self.requests + 1 > int(self.max_requests):
                raise BudgetStop("manager_requests")
        if self.max_runs is not None and operation == "worker_run":
            if self.runs + 1 > int(self.max_runs):
                raise BudgetStop("charged_runs")
        if self.max_hours is not None:
            limit = float(self.max_hours)
            room = self.last_operation_s / 3600.0 if self.last_operation_s > 0 else 0.0
            if limit <= 0 or self.elapsed_hours() + room > limit + 1e-12:
                raise BudgetStop("pair_hours")

    def charge(self, operation: str, seconds: float) -> None:
        if not self.enabled:
            return
        self.last_operation_s = max(0.0, float(seconds))
        if operation == "manager_request":
            self.requests += 1
        elif operation == "worker_run":
            self.runs += 1


class _BudgetedManager:
    def __init__(self, inner: Any, guard: BudgetGuard):
        self._inner = inner
        self._guard = guard

    def __getattr__(self, name: str):
        return getattr(self._inner, name)

    def propose(self, *args, **kwargs):
        self._guard.check("manager_request")
        t0 = time.monotonic()
        try:
            return self._inner.propose(*args, **kwargs)
        finally:
            self._guard.charge("manager_request", time.monotonic() - t0)


class _SearchLimitWorker:
    """Wrap a worker: 600 s limit hit raises immediately and never becomes a training result."""

    def __init__(self, inner: Any, limit_s: float = SEARCH_RUN_LIMIT_S):
        self._inner = inner
        self._limit_s = float(limit_s)
        timeout = getattr(inner, "_timeout", None)
        if isinstance(timeout, (int, float)) and timeout > self._limit_s:
            try:
                setattr(inner, "_timeout", self._limit_s)
            except Exception:  # pragma: no cover - read-only worker attribute
                pass

    def __getattr__(self, name: str):
        return getattr(self._inner, name)

    def _check(self, result: Any):
        if _is_limit_result(result):
            raise WorkerLimitHit(f"search run limit hit after {self._limit_s}s")
        return result

    def run_trial(self, *args, **kwargs):
        return self._check(self._inner.run_trial(*args, **kwargs))

    def run_trial_at_seed(self, *args, **kwargs):
        if not hasattr(self._inner, "run_trial_at_seed"):
            raise AttributeError("run_trial_at_seed")
        return self._check(self._inner.run_trial_at_seed(*args, **kwargs))


class _BudgetedWorker:
    def __init__(self, inner: Any, guard: BudgetGuard):
        self._inner = inner
        self._guard = guard

    def __getattr__(self, name: str):
        return getattr(self._inner, name)

    def _call(self, method: str, *args, **kwargs):
        self._guard.check("worker_run")
        t0 = time.monotonic()
        try:
            return getattr(self._inner, method)(*args, **kwargs)
        finally:
            self._guard.charge("worker_run", time.monotonic() - t0)

    def run_trial(self, *args, **kwargs):
        return self._call("run_trial", *args, **kwargs)

    def run_trial_at_seed(self, *args, **kwargs):
        if not hasattr(self._inner, "run_trial_at_seed"):
            raise AttributeError("run_trial_at_seed")
        return self._call("run_trial_at_seed", *args, **kwargs)
_HEX64 = re.compile(r"[0-9a-f]{64}")
_HEX40 = re.compile(r"[0-9a-f]{40}")
_LOOPBACK = ("127.0.0.1", "localhost", "::1")
OLLAMA_PORT = 11434
# Released D3SidecarPrior default (poll_s=30.0); exposed for the synthetic waiting-event test.
SIDECAR_POLL_S = 30.0

# The pinned harness (9bb41680) classifies these as transport/server-loss errors
# (autoresearch/llm/transport_retry.py). OpenAI-client connection/timeout classes do not
# inherit Python's built-in ConnectionError/TimeoutError.
_TRANSPORT_ATTEMPT_CLASSES = frozenset({
    "connection_refused", "connection_reset", "connection_aborted", "connect_error",
    "server_disconnected", "read_error", "write_error", "unexpected_eof",
    "runner_terminated", "incomplete_read", "connection_error", "server_5xx",
})
_TRANSPORT_NAME_HINTS = (
    "APIConnectionError", "APITimeoutError", "ConnectError", "ConnectTimeout",
    "ReadTimeout", "WriteTimeout", "PoolTimeout", "RemoteProtocolError", "ReadError",
    "WriteError", "IncompleteRead", "RemoteDisconnected", "NetworkError",
    "TransportError", "TimeoutException", "URLError",
)


class RunnerError(RuntimeError):
    """Fail-closed refusal before a campaign attempt is created, or a bad attempt."""


def _exception_chain(exc: BaseException):
    seen: set[int] = set()
    stack = [exc]
    while stack and len(seen) < 12:
        current = stack.pop(0)
        if current is None or id(current) in seen:
            continue
        seen.add(id(current))
        yield current
        stack.extend([getattr(current, "__cause__", None), getattr(current, "__context__", None)])


def _http_status_code(current: BaseException) -> int | None:
    for candidate in (getattr(current, "status_code", None),
                      getattr(getattr(current, "response", None), "status_code", None)):
        if _is_int(candidate):
            return int(candidate)
    return None


def classify_proposer_transport_loss(exc: BaseException) -> str | None:
    """Return the transport-loss class of a proposer failure, or None for other failures.

    A server that goes away raises the OpenAI client's own connection/timeout class
    (e.g. openai.APIConnectionError / openai.APITimeoutError), not ConnectionError.  An
    HTTP 5xx is the pinned harness's ``server_5xx`` transport/server-loss class.  An HTTP
    200 reply that is a malformed proposal is not an exception here: the released manager
    records it as a charged invalid request (parse_failed) and the campaign continues.
    """
    attempts = getattr(exc, "llm_call_attempts", None)
    if isinstance(attempts, list) and attempts:
        last = attempts[-1]
        if isinstance(last, Mapping):
            klass = last.get("error_class")
            if isinstance(klass, str) and klass in _TRANSPORT_ATTEMPT_CLASSES:
                return klass
    for current in _exception_chain(exc):
        if isinstance(current, (ConnectionError, TimeoutError)):
            return type(current).__name__
        names = [cls.__name__ for cls in type(current).__mro__]
        for name in names:
            if "APIConnectionError" in name:
                return "APIConnectionError"
            if "APITimeoutError" in name:
                return "APITimeoutError"
        for name in names:
            if name in _TRANSPORT_NAME_HINTS:
                return name
        for name in names:
            if "Timeout" in name and not name.endswith("Error") or name.lower() in ("timeout",):
                return name
        status = _http_status_code(current)
        if status is not None and 500 <= status <= 599:
            return "server_5xx"
    return None


@dataclass(frozen=True)
class ValidatedManifest:
    doc: Mapping[str, Any]
    sha256: str
    d3: A.Manifest
    d3_doc: Mapping[str, Any]
    base_dir: Path | None
    arm: str
    code_commit: str
    task: str
    campaign_id: str
    start_seed: int
    repetition: int
    arm_order: tuple[str, ...]
    audit_seeds: tuple[int, ...]
    max_attempts: int
    pins: Mapping[str, Any]
    binding: Mapping[str, Any]


def _utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _write_exclusive_json(path: Path, payload: Mapping, *, mode: int = 0o600) -> None:
    raw = (json.dumps(payload, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, mode)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)


def _strict_json(raw: bytes, what: str):
    def pairs(items):
        out = {}
        for k, v in items:
            if k in out:
                raise RunnerError(f"{what}: duplicate JSON key {k!r}")
            out[k] = v
        return out

    def constant(value):
        raise RunnerError(f"{what}: non-finite JSON constant {value}")

    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs, parse_constant=constant)
    except (UnicodeDecodeError, ValueError) as exc:
        raise RunnerError(f"{what}: invalid strict JSON") from exc


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_finite(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(float(value))


def _hex(value, what: str, pattern=_HEX64) -> str:
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise RunnerError(f"{what} must be a full {'64' if pattern is _HEX64 else '40'}-hex digest/commit")
    return value


def _loopback_url(value, what: str, *, require_v1: bool, forbid_ollama: bool) -> str:
    if not isinstance(value, str) or not value:
        raise RunnerError(f"{what} must be a non-empty URL")
    try:
        parsed = urlparse(value)
        port = parsed.port
    except ValueError as exc:
        raise RunnerError(f"{what} is not a valid URL") from exc
    if parsed.scheme != "http" or parsed.hostname not in _LOOPBACK or port is None:
        raise RunnerError(f"{what} must be http on a loopback address with an explicit port (pinned local server)")
    if forbid_ollama and port == OLLAMA_PORT:
        raise RunnerError(f"{what} uses the default Ollama port {OLLAMA_PORT}; D.3b uses the manifest's pinned llama-server")
    if require_v1 and parsed.path.rstrip("/") != "/v1":
        raise RunnerError(f"{what} must address the pinned llama-server /v1 endpoint")
    if not require_v1 and parsed.path not in ("", "/"):
        raise RunnerError(f"{what} must be the loopback sidecar base address without a path")
    return value


def _resolve_pin_path(path_value: str, base_dir: Path | None) -> Path:
    path = Path(path_value)
    if not path.is_absolute() and base_dir is not None:
        path = Path(base_dir) / path
    return path


def validate_manifest(doc: Mapping, *, base_dir: Path | None = None,
                      repo_root: Path | str | None = None) -> ValidatedManifest:
    """Validate the §4A manifest: released D.3 validation plus the §4A bindings."""
    if not isinstance(doc, Mapping) or doc.get("schema") != SCHEMA:
        raise RunnerError(f"manifest schema must be {SCHEMA!r}")
    d3_doc = doc.get("d3")
    if not isinstance(d3_doc, Mapping):
        raise RunnerError("manifest d3 block must be the released r1_d3_campaign_manifest/v1 object")
    # Released validation: W/cap/trial budget/memory mode/verify settings/harness pin/
    # proposer fields/nodes + arm set, constants/noise/predeclaration/split file hashes.
    d3_manifest = A.load_manifest(d3_doc, repo_root=repo_root)
    a4 = doc.get("a4")
    if not isinstance(a4, Mapping):
        raise RunnerError("manifest a4 block must be a mapping")
    arm = a4.get("arm")
    if arm not in LIVE_ARMS:
        raise RunnerError(f"unknown §4A live arm {arm!r}; declared live arms are {LIVE_ARMS}")
    # The D3 block names the released controller environment the live arm replaces.
    if arm in ("F", "X"):
        if d3_manifest.stage != "b" or "A5" not in d3_manifest.arms:
            raise RunnerError("F/X require the released stage-b A5 environment (stage 'b', arms including A5)")
    else:
        if d3_manifest.stage != "a" or "LADDER" not in d3_manifest.arms:
            raise RunnerError("L requires the released stage-a LADDER environment (stage 'a', arms including LADDER)")

    _loopback_url(d3_doc["proposer"]["base_url"], "proposer.base_url",
                  require_v1=True, forbid_ollama=True)
    route = d3_doc.get("route")
    if not isinstance(route, Mapping):
        raise RunnerError("d3.route must pin the proposer server digest")
    server_sha = _hex(route.get("llama_server_sha256"), "d3.route.llama_server_sha256")

    code_commit = _hex(a4.get("code_commit"), "a4.code_commit", _HEX40)
    start = a4.get("start")
    if not isinstance(start, Mapping):
        raise RunnerError("a4.start must be a mapping")
    campaign_id = start.get("campaign_id")
    task = start.get("task")
    start_seed = start.get("start_seed")
    repetition = start.get("repetition", 0)
    if not isinstance(campaign_id, str) or not campaign_id:
        raise RunnerError("a4.start.campaign_id must be a non-empty string")
    if not isinstance(task, str) or task not in d3_manifest.nodes:
        raise RunnerError(f"a4.start.task must be one of the manifest nodes {d3_manifest.nodes}")
    if not _is_int(start_seed) or start_seed <= 0:
        raise RunnerError("a4.start.start_seed must be a positive integer")
    if not _is_int(repetition) or repetition < 0:
        raise RunnerError("a4.start.repetition must be a non-negative integer")
    instance_id = f"{task}__s{start_seed}"
    if campaign_id != instance_id:
        raise RunnerError(f"a4.start.campaign_id must equal the released instance id {instance_id!r}")
    order = a4.get("arm_order")
    if (not isinstance(order, list) or not order or any(a not in LIVE_ARMS for a in order)
            or len(set(order)) != len(order)):
        raise RunnerError(f"a4.arm_order must be a non-empty list of distinct live arms {LIVE_ARMS}")
    if arm not in order:
        raise RunnerError(f"a4.arm {arm!r} is not in a4.arm_order")
    seeds = a4.get("audit_seeds")
    if (not isinstance(seeds, list) or len(seeds) != AUDIT_K
            or any(not _is_int(s) or s <= 0 for s in seeds) or len(set(seeds)) != len(seeds)):
        raise RunnerError(f"a4.audit_seeds must be exactly {AUDIT_K} distinct positive integers")
    max_attempts = a4.get("max_attempts", 1)
    if not _is_int(max_attempts) or max_attempts < 1:
        raise RunnerError("a4.max_attempts must be a positive integer")

    pins = a4.get("pins")
    if not isinstance(pins, Mapping):
        raise RunnerError("a4.pins must be a mapping")
    sidecar_digest = None
    x_model_sha = None
    if arm in ("F", "X"):
        sc = pins.get("sidecar")
        if not isinstance(sc, Mapping):
            raise RunnerError(f"{arm}: a4.pins.sidecar is required")
        _loopback_url(sc.get("url"), "sidecar.url", require_v1=False, forbid_ollama=False)
        sidecar_digest = _hex(sc.get("expected_digest"), "sidecar.expected_digest")
        xm = pins.get("x_model")
        if not isinstance(xm, Mapping):
            raise RunnerError(f"{arm}: a4.pins.x_model is required")
        if not isinstance(xm.get("path"), str) or not xm["path"]:
            raise RunnerError("x_model.path must be a non-empty string")
        x_model_sha = _hex(xm.get("sha256"), "x_model.sha256")

    bindings = validate_bindings(a4, arm=str(arm), pins=pins)
    binding = {
        "arm": arm, "task": task, "campaign_id": campaign_id, "start_seed": start_seed,
        "repetition": repetition, "arm_order": list(order), "audit_seeds": list(seeds),
        "code_commit": code_commit, "harness_commit": d3_manifest.harness_commit,
        "constants_sha256": d3_manifest.constants.sha256,
        "proposer_model_sha256": d3_manifest.proposer_model_sha256,
        "proposer_base_url": d3_manifest.proposer_base_url,
        "server_sha256": server_sha, "sidecar_digest": sidecar_digest,
        "x_model_sha256": x_model_sha, "d3_stage": d3_manifest.stage,
        "d3_arms": list(d3_manifest.arms), "max_attempts": max_attempts,
        "bindings": bindings,
    }
    return ValidatedManifest(
        doc=doc, sha256="", d3=d3_manifest, d3_doc=d3_doc, base_dir=Path(base_dir) if base_dir else None,
        arm=str(arm), code_commit=code_commit, task=str(task), campaign_id=str(campaign_id),
        start_seed=int(start_seed), repetition=int(repetition), arm_order=tuple(order),
        audit_seeds=tuple(seeds), max_attempts=int(max_attempts), pins=pins, binding=binding,
    )


def _load_validated(path: Path | str, expected_sha256: str, *,
                    repo_root: Path | str | None = None) -> ValidatedManifest:
    path = Path(path)
    if not isinstance(expected_sha256, str) or not _HEX64.fullmatch(expected_sha256):
        raise RunnerError("manifest sha256 must be a full 64-hex digest")
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise RunnerError(f"manifest unavailable: {exc}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if actual != expected_sha256:
        raise RunnerError(f"manifest sha256 {actual} differs from the pinned {expected_sha256}")
    doc = _strict_json(raw, "manifest")
    info = validate_manifest(doc, base_dir=path.resolve().parent, repo_root=repo_root)
    return ValidatedManifest(**{**info.__dict__, "sha256": actual})


def load_manifest(path: Path | str, expected_sha256: str, *,
                  repo_root: Path | str | None = None) -> tuple[dict, str]:
    info = _load_validated(path, expected_sha256, repo_root=repo_root)
    return dict(info.doc), info.sha256


def validate_manifest_for_load(path: Path | str, expected_sha256: str, *,
                               repo_root: Path | str | None = None) -> ValidatedManifest:
    """Validated manifest including the pinned digest (used by the audit-plan builder)."""
    return _load_validated(path, expected_sha256, repo_root=repo_root)


def check_retry_allowed(prior_terminal_path: Path | str, *, manifest_sha256: str, attempt: int,
                        max_attempts: int) -> dict:
    path = Path(prior_terminal_path)
    if not path.is_file():
        raise RunnerError(f"prior terminal record missing: {path}")
    try:
        prior = _strict_json(path.read_bytes(), "prior terminal")
    except OSError as exc:
        raise RunnerError(f"prior terminal unavailable: {exc}") from exc
    reconciliation_schema = "paperb_a4_attempt_reconciliation/v1"
    if prior.get("schema") == reconciliation_schema:
        process = prior.get("process")
        if prior.get("counts_as") != "lost_attempt" or not isinstance(process, Mapping) \
                or process.get("alive") is not False or prior.get("status") != "INFRASTRUCTURE_STOP" \
                or prior.get("retry_allowed") is not True:
            raise RunnerError("reconciliation record is not a lost-attempt infrastructure STOP")
    elif prior.get("schema") != TERMINAL_SCHEMA:
        raise RunnerError("prior terminal has an unexpected schema")
    if not _is_int(attempt) or attempt < 2 or attempt > max_attempts:
        raise RunnerError(f"attempt {attempt} is outside 2..{max_attempts}")
    if prior.get("manifest_sha256") != manifest_sha256:
        raise RunnerError("prior terminal manifest digest differs")
    if prior.get("attempt") != attempt - 1:
        raise RunnerError("prior terminal is not the immediately preceding attempt")
    stop_class = prior.get("stop_class") or classify_stop_class(prior.get("error"))
    cpu_retry = stop_class in ("cpu_admission_retry", "cpu_admission_refusal")
    if cpu_retry:
        # R1-BC-CPU-ADMISSION-RETRY: zero exposure, remaining budget checked, one in total.
        zero_ok = (prior.get("scientific_exposure") in (0, None) and prior.get("scientific_access") in (False, None)
                   and prior.get("exposure") in (0, None))
        remaining = prior.get("remaining_budget") if isinstance(prior.get("remaining_budget"), Mapping) \
            else prior.get("budget_remaining")
        if not zero_ok or not isinstance(remaining, Mapping) or not prior.get("operation_key"):
            raise RunnerError("CPU admission retry lacks zero exposure, remaining budget or operation key")
        if prior.get("status") not in ("INFRASTRUCTURE_STOP", "STOP") or prior.get("retry_allowed") is not True:
            raise RunnerError("CPU admission retry prior state is not eligible")
        if prior.get("retry_kind") not in (None, "cpu_admission") or prior.get("infrastructure_retry_used") is True:
            raise RunnerError("CPU admission retry cannot be combined with another retry")
        return prior
    if prior.get("status") != "INFRASTRUCTURE_STOP" or prior.get("retry_allowed") is not True:
        raise RunnerError("prior attempt was not an infrastructure STOP eligible for one retry")
    if prior.get("retry_kind") == "cpu_admission" or prior.get("cpu_admission_retry_used") is True:
        raise RunnerError("retry kinds cannot be combined")
    if stop_class not in ("service_lost", "digest_or_pin_drift", "operational") and \
            not any(str(prior.get("error") or "").startswith(c) for c in INFRASTRUCTURE_RETRY_CAUSES):
        raise RunnerError("prior attempt lacks a verified infrastructure cause")
    job_id = prior.get("job_id") or prior.get("scheduler_job_id") or prior.get("intent_job_id")
    if not isinstance(job_id, str) or not job_id:
        raise RunnerError("prior attempt lacks its job id")
    if prior.get("spending_reconciled") is not True and not isinstance(prior.get("reconciled_spending"), Mapping) \
            and prior.get("schema") != reconciliation_schema:
        raise RunnerError("prior attempt lacks reconciled spending")
    return prior


def _check_x_model_pin(info: ValidatedManifest) -> Path:
    if info.arm not in ("F", "X"):
        return Path()
    xm = info.pins["x_model"]
    path = _resolve_pin_path(str(xm["path"]), info.base_dir)
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise RunnerError(f"X model file unavailable: {path}: {exc}") from exc
    actual = hashlib.sha256(raw).hexdigest()
    if actual != str(xm["sha256"]):
        raise RunnerError(f"X model sha256 {actual} differs from the pinned {xm['sha256']}")
    return path


def _cache_candidates(node: str, harness: Path, data_cache_root: str | None) -> list[Path]:
    src = Path(harness) / "nodes" / node
    candidates: list[Path] = []
    if data_cache_root:
        root = Path(data_cache_root)
        if root.name == node:
            candidates.append(root / "data_cache")
        else:
            candidates += [root / node / "data_cache", root / "data_cache"]
    candidates.append(src / "data_cache")
    return candidates


def _require_openml_cache(node: str, *, harness: Path, data_cache_root: str | None,
                          spec_node=None) -> None:
    """Precheck the released prepare_node_dir cache rule before it creates a directory.

    ``adapter.prepare_node_dir`` copies the node tree before checking the OpenML cache;
    this wrapper runs the same candidate check first so refusal leaves no node directory.
    """
    src = Path(harness) / "nodes" / node
    if not src.is_dir():
        raise A.AdapterStop(f"harness node tree not found: {src}")
    if not node.startswith("openml_"):
        return
    cache = src / "data_cache"
    if cache.is_dir():
        return
    candidates = _cache_candidates(node, harness, data_cache_root)
    if not any(c.is_dir() for c in candidates):
        raise A.AdapterStop(f"{node}: no data_cache under {[str(c) for c in candidates]}")


def _make_a4_factory(info: ValidatedManifest, constants: A.Constants, *,
                     harness: Path | str | None = None,
                     apply_env: bool = True,
                     manager_factory: Callable[[A.Manifest, int, int], Any] | None = None,
                     worker_factory: Callable[[Path, int], Any] | None = None,
                     tokenizers: Mapping | None = None,
                     capture: list | None = None,
                     attempt: int = 1,
                     limits: Mapping[str, Any] | None = None,
                     prior_usage: Mapping[str, Any] | None = None):
    """Thin controller-substituted wrapper over ``adapter.make_campaign_factory``.

    The released factory accepts no injected controller; this reproduces its body with the
    released helpers (node preparation, node context, constants, proposer environment and
    manager, worker, budgets, event store and ``wrap``) and substitutes only F/X/L from
    ``a4_live_binding``.  The released D.3 files are unchanged.
    """
    manifest = info.d3
    root = Path(harness) if harness is not None else Path(harness_root())
    if apply_env:
        A.apply_proposer_environment(manifest)
    build_manager = manager_factory or A._manager
    pins = info.pins
    base_dir = info.base_dir
    guard = BudgetGuard(limits if limits is not None else info.doc.get("a4", {}).get("limits"),
                        attempt, prior_usage)

    def build_worker(node_dir: Path, seed: int) -> Any:
        if worker_factory is not None:
            inner = worker_factory(node_dir, seed)
        else:
            from autoresearch.worker.local_worker import LocalWorker
            try:
                inner = LocalWorker(node_root=node_dir, artifact_dir=node_dir.parent / "art",
                                    timeout_seconds=SEARCH_RUN_LIMIT_S,
                                    train_seed=int(seed), split_seed=int(seed))
            except TypeError:
                inner = LocalWorker(node_root=node_dir, artifact_dir=node_dir.parent / "art",
                                    train_seed=int(seed), split_seed=int(seed))
        wrapped = _SearchLimitWorker(inner)
        return _BudgetedWorker(wrapped, guard) if guard.enabled else wrapped

    def get_tokenizers() -> Mapping:
        if tokenizers is not None:
            return dict(tokenizers)
        from r1.c3.train.serialize import pool_tokenizers
        return pool_tokenizers(local_files_only=True)

    def factory(spec: Any, seed: int, campaign_dir: Path, recorder: SnapshotRecorder):
        arm, node = str(spec.arm), str(spec.node)
        if arm not in LIVE_ARMS:
            raise A.AdapterStop(f"§4A live arm {arm!r} is not one of {LIVE_ARMS}")
        if arm != info.arm:
            raise A.AdapterStop(f"chunk arm {arm!r} differs from manifest arm {info.arm!r}")
        if node not in manifest.nodes:
            raise A.AdapterStop(f"node {node!r} is not in the manifest")
        if str(spec.stage) != STAGE:
            raise A.AdapterStop(f"chunk stage {spec.stage!r} is not the §4A stage {STAGE!r}")
        spec_node = A.load_registered_node(node, repo_root=root)
        _require_openml_cache(node, harness=root, data_cache_root=manifest.data_cache_root,
                              spec_node=spec_node)
        node_dir = A.prepare_node_dir(node, Path(campaign_dir) / "node", spec=spec_node, harness=root,
                                      data_cache_root=manifest.data_cache_root)
        ctx = A.node_context(node, node_dir, spec_node, constants)
        campaign_id = spec.instance_id(seed)
        event_store = A._event_store(Path(campaign_dir) / "events.jsonl")

        def progress(record):
            from autoresearch.control_plane.events import emit
            emit(event_store, campaign_id=campaign_id,
                 trial_id=f"{campaign_id}-trial-{record['budget_index']:03d}",
                 event_type="sidecar_waiting", payload=record)

        if arm in ("F", "X"):
            from r1.c3.d3_verify_namespaces import check_verify_namespaces
            check_verify_namespaces(A.VERIFY_SEED_BASE)

        tokenizers_map = get_tokenizers() if arm in ("F", "X") else None
        fallback = A.build_prior("A1", node, constants) if arm in ("F", "X") else None
        sigma_cmp = {
            "local": constants.noise[node]["sigma_local"],
            "structural": constants.noise[node]["sigma_structural"],
        }
        sidecar_prior = None
        if arm in ("F", "X"):
            sc = pins["sidecar"]
            sidecar_prior = D3SidecarPrior(
                str(sc["url"]), fallback, name="A5", expected_digest=str(sc["expected_digest"]),
                poll_s=SIDECAR_POLL_S, on_progress=progress,
            )
        ledger_path = Path(campaign_dir) / "a4_ledger.jsonl"
        shadow_path = Path(campaign_dir) / "shadow.jsonl"
        model_pin = pins.get("model_pin")
        calibration_pin = pins.get("calibration_pin")
        if arm == "F":
            xm = pins["x_model"]
            xpath = _resolve_pin_path(str(xm["path"]), base_dir)
            arm_obj = LB.make_f_arm(
                ctx, tokenizers_map, sidecar_prior, ledger_path=ledger_path, start_id=campaign_id,
                fallback=fallback, on_progress=progress,
                shadow_x_model_path=xpath, shadow_x_model_sha256=str(xm["sha256"]),
                model_pin=model_pin, calibration_pin=calibration_pin,
                shadow_log_path=shadow_path, sigma_cmp=sigma_cmp,
                verify_runs=A.VERIFY_RUNS, split_policy=A.VERIFY_SPLIT_POLICY,
            )
        elif arm == "X":
            xm = pins["x_model"]
            xpath = _resolve_pin_path(str(xm["path"]), base_dir)
            arm_obj = LB.make_x_arm(
                ctx, tokenizers_map, None, ledger_path=ledger_path, start_id=campaign_id,
                shadow_prior=sidecar_prior, fallback=fallback,
                x_model_path=xpath, x_model_sha256=str(xm["sha256"]),
                model_pin=model_pin, calibration_pin=calibration_pin,
                shadow_log_path=shadow_path, on_progress=progress, sigma_cmp=sigma_cmp,
                verify_runs=A.VERIFY_RUNS, split_policy=A.VERIFY_SPLIT_POLICY,
            )
        else:
            g2 = {n: {"c": constants.ladder[n]["c"], "eta": constants.ladder[n]["eta"]}
                  for n in constants.ladder}
            arm_obj = LB.make_ladder_arm(
                ctx, ledger_path=ledger_path, start_id=campaign_id, task=node,
                g2_constants=g2, model_pin=model_pin, calibration_pin=calibration_pin,
            )
        d3_label = {"F": "A5", "X": "A5", "L": "LADDER"}[arm]
        kwargs = A.campaign_kwargs(d3_label, arm_obj, verify_runs=A.VERIFY_RUNS,
                                   verify_seed_base=A.VERIFY_SEED_BASE)
        kwargs.update({
            "node_spec": spec_node,
            "campaign_id": campaign_id,
            "manager_mode": "langgraph_manager",
            "memory_mode": A.MEMORY_MODE,
            "records_path": Path(campaign_dir) / "ledger.jsonl",
            "worker": build_worker(node_dir, seed),
            "proposal_backend": (_BudgetedManager(build_manager(manifest, seed, spec.repetition), guard)
                                 if guard.enabled else build_manager(manifest, seed, spec.repetition)),
            "event_store": event_store,
        })
        if capture is not None:
            capture.append(arm_obj)
        return A.wrap(kwargs, recorder), (lambda rec: A._ended_on(rec, d3_label))

    return factory


def make_a4_campaign_factory(info: ValidatedManifest, constants: A.Constants, **kwargs):
    return _make_a4_factory(info, constants, **kwargs)


def _process_start_time(pid: int) -> int | None:
    """Linux /proc/<pid>/stat field 22 starttime, or None when /proc is unavailable."""
    try:
        text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
        rest = text[text.rindex(")") + 2:].split()
        return int(rest[19])
    except (OSError, ValueError, IndexError):
        return None


def run_campaign_from_manifest(manifest_path: Path | str, out_dir: Path | str, *,
                               manifest_sha256: str, attempt: int = 1,
                               prior_terminal: Path | str | None = None,
                               observed: Mapping | None = None,
                               worker_factory: Callable[[Path, int], Any] | None = None,
                               manager_factory: Callable[[A.Manifest, int, int], Any] | None = None,
                               tokenizers: Mapping | None = None,
                               harness: Path | str | None = None,
                               apply_env: bool = True,
                               repo_root: Path | str | None = None) -> dict:
    """Run one §4A campaign attempt through the released D.3 chunk/recorder path.

    Manifest validation, pin+cache+hardware preflight, retry admission and the absent
    attempt directory are checked before a directory is created.  Failures during the
    campaign preserve the attempt and write a terminal record; only an infrastructure
    STOP can be followed by a fresh attempt directory with the same manifest digest.
    """
    mpath = Path(manifest_path).resolve()
    info = _load_validated(mpath, manifest_sha256, repo_root=repo_root)
    if not _is_int(attempt) or attempt < 1:
        raise RunnerError("attempt must be a positive integer")
    if attempt > info.max_attempts:
        raise RunnerError(f"attempt {attempt} exceeds a4.max_attempts {info.max_attempts}")
    out = Path(out_dir)
    if out.exists():
        raise RunnerError(f"refusing existing campaign attempt directory {out} (never resumed)")
    if attempt > 1:
        if prior_terminal is None:
            raise RunnerError("attempt > 1 requires --prior-terminal")
        check_retry_allowed(prior_terminal, manifest_sha256=info.sha256, attempt=attempt,
                            max_attempts=info.max_attempts)
    elif prior_terminal is not None:
        raise RunnerError("--prior-terminal is only valid for attempt > 1")

    root = Path(harness) if harness is not None else Path(harness_root())
    # Preflight before creating the attempt directory.
    _check_x_model_pin(info)
    if apply_env:
        A.apply_proposer_environment(info.d3)
    spec_node = A.load_registered_node(info.task, repo_root=root)
    _require_openml_cache(info.task, harness=root, data_cache_root=info.d3.data_cache_root,
                          spec_node=spec_node)
    if not isinstance(observed, Mapping):
        raise RunnerError("the released run_chunk path needs the observed hardware record")
    chunk_manifest = info.d3.chunk_manifest()
    spec = ChunkSpec(
        stage=STAGE, arm=info.arm, node=info.task, repetition=info.repetition,
        instance_seeds=(info.start_seed,), W=A.W, llm_cap=A.LLM_CAP,
        launcher=str(info.doc.get("a4", {}).get("launcher", "direct")),
        host=str(info.doc.get("a4", {}).get("host", "local")),
        campaign_model_source=dict(info.d3.raw["campaign_model_source"]),
        notes={"a4_manifest_sha256": info.sha256, "a4_manifest_path": str(mpath),
               "a4_binding": dict(info.binding)},
    )
    from r1.c3.d3.campaign_chunk import ChunkStop, check_hardware
    try:
        check_hardware(spec, observed, chunk_manifest)
        # Same pinned G2 constants/fallback/noise validation as the released path.
        constants = A.load_constants(info.d3)
    except A.AdapterStop:
        raise
    except ChunkStop as exc:
        raise RunnerError(f"observed hardware refused: {exc}") from exc

    out.mkdir(parents=True, mode=0o700, exist_ok=False)
    intent = {
        "schema": INTENT_SCHEMA, "status": "RUNNING", "out_dir": str(out),
        "pid": os.getpid(), "process_start_time": _process_start_time(os.getpid()),
        "manifest_path": str(mpath), "manifest_sha256": info.sha256,
        "attempt": attempt, "stage": STAGE, "arm": info.arm,
        "campaign_id": info.campaign_id, "task": info.task,
        "start_seed": info.start_seed, "repetition": info.repetition,
        "W": A.W, "llm_cap": A.LLM_CAP, "verify_runs": A.VERIFY_RUNS,
        "verify_seed_base": A.VERIFY_SEED_BASE,
        "arm_order": list(info.arm_order), "audit_seeds": list(info.audit_seeds),
        "binding": dict(info.binding), "started_utc": _utc_now(),
    }
    _write_exclusive_json(out / "intent.json", intent)
    chunk_dir = out / "chunk"
    cdir = chunk_dir / "campaigns" / info.campaign_id
    captured: list = []
    factory = _make_a4_factory(
        info, constants, harness=root, apply_env=apply_env,
        manager_factory=manager_factory, worker_factory=worker_factory,
        tokenizers=tokenizers, capture=captured,
        attempt=attempt, limits=info.doc.get("a4", {}).get("limits"),
        prior_usage=info.doc.get("a4", {}).get("usage"),
    )
    status, retry_allowed, error, stop_class = "COMPLETE", False, None, None
    private_error = None
    summary = None
    try:
        summary = run_chunk(spec, chunk_dir, factory, manifest=chunk_manifest, observed=observed)
    except WorkerLimitHit as exc:
        exclusive = bool(observed.get("exclusive") is True or info.doc.get("a4", {}).get("exclusive_host") is True)
        status = "STOP" if exclusive else "INFRASTRUCTURE_STOP"
        retry_allowed = False
        stop_class = "limit_hit"
        error = "WorkerLimitHit"
        private_error = _write_private_error(out, cdir, f"{type(exc).__name__}: {exc}")
    except BudgetStop as exc:
        status, retry_allowed = "BUDGET_STOP", False
        stop_class = "budget_stop"
        error = "BudgetStop"
        private_error = _write_private_error(out, cdir, f"BudgetStop: {exc.operation}")
    except ScienceStop as exc:
        status, retry_allowed = "STOP", False
        stop_class = exc.stop_class
        error = type(exc).__name__
        private_error = _write_private_error(out, cdir, f"{type(exc).__name__}: {exc.message}")
    except SidecarLost as exc:
        status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
        error = "SidecarLost"
        private_error = _write_private_error(out, cdir, f"SidecarLost: {exc}")
    except SidecarPinMismatch as exc:
        status, retry_allowed, stop_class = "STOP", False, "digest_or_pin_drift"
        error = "SidecarPinMismatch"
        private_error = _write_private_error(out, cdir, f"SidecarPinMismatch: {exc}")
    except Exception as exc:  # noqa: BLE001 - preserve every failure as a terminal STOP
        transport = classify_proposer_transport_loss(exc)
        private_text = f"{type(exc).__name__}: {exc}"
        if transport is not None:
            status, retry_allowed, stop_class = "INFRASTRUCTURE_STOP", True, "service_lost"
            error = f"ProposerTransportLoss({transport})"
        else:
            stop_class = classify_stop_class(private_text, exc)
            status, retry_allowed, error = "STOP", False, type(exc).__name__
        private_error = _write_private_error(out, cdir, private_text)

    final_path = cdir / "snapshots" / "final.json"
    if status == "COMPLETE" and (not isinstance(summary, Mapping)
                                 or int(summary.get("campaigns", 0) or 0) != 1
                                 or not final_path.is_file()):
        status, retry_allowed, error = "STOP", False, "released chunk summary/final snapshot missing"
    arm_obj = captured[-1] if captured else None
    runs_path = cdir / "runs.jsonl"
    records_written = 0
    if runs_path.is_file():
        records_written = sum(1 for line in runs_path.read_text(encoding="utf-8").splitlines()
                              if line.strip())
    ledger_path = cdir / "a4_ledger.jsonl"
    terminal = {
        "schema": TERMINAL_SCHEMA, "status": status, "retry_allowed": bool(retry_allowed),
        "stop_class": stop_class, "error": error, "private_error_path": private_error,
        "out_dir": str(out), "manifest_path": str(mpath),
        "manifest_sha256": info.sha256, "attempt": attempt, "stage": STAGE,
        "arm": info.arm, "campaign_id": info.campaign_id, "task": info.task,
        "start_seed": info.start_seed, "repetition": info.repetition,
        "job_id": str(info.doc.get("a4", {}).get("job_id") or
                     f"a4-{info.sha256[:16]}-attempt-{attempt}"),
        "spending_reconciled": True,
        "spending": {"worker_runs": int(records_written), "manager_requests": int(getattr(arm_obj, "decide_calls", 0) or 0)},
        "exposure": 0,
        "memory_mode": A.MEMORY_MODE, "W": A.W, "llm_cap": A.LLM_CAP,
        "verify_runs": A.VERIFY_RUNS, "verify_seed_base": A.VERIFY_SEED_BASE,
        "arm_order": list(info.arm_order), "audit_seeds": list(info.audit_seeds),
        "binding": dict(info.binding), "bindings": dict(info.binding.get("bindings") or {}),
        "prediction_ledger_sha256": (info.binding.get("bindings") or {}).get("prediction_ledger_sha256"),
        "completed_utc": _utc_now(),
        "campaign_dir": str(cdir), "chunk_dir": str(chunk_dir),
        "records_written": int(records_written),
        "decide_calls": int(getattr(arm_obj, "decide_calls", 0) or 0),
        "ledger_entries": int(getattr(getattr(arm_obj, "ledger", None), "count", 0) or 0),
        "shadow_records": len(getattr(arm_obj, "shadow_records", []) or []),
        "ledger_sha256": _sha256_file(ledger_path),
        "forecast_ledger_sha256": _sha256_file(ledger_path),
        "harness_ledger_sha256": _sha256_file(cdir / "ledger.jsonl"),
        "shadow_sha256": _sha256_file(cdir / "shadow.jsonl"),
        "events_sha256": _sha256_file(cdir / "events.jsonl"),
        "runs_sha256": _sha256_file(runs_path),
        "final_snapshot_sha256": _sha256_file(final_path),
        "campaign_sha256": _sha256_file(cdir / "campaign.json"),
        "chunk_summary_sha256": _sha256_file(chunk_dir / "summary.json"),
        "chunk_sha256": _sha256_file(chunk_dir / "chunk.json"),
        "chunk_sums_sha256": _sha256_file(chunk_dir / "SHA256SUMS"),
    }
    _write_exclusive_json(out / "terminal.json", terminal)
    return terminal


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--manifest-sha256", required=True)
    ap.add_argument("--observed", required=True, type=Path,
                    help="observed hardware record required by released campaign_chunk.run_chunk")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--attempt", type=int, default=1)
    ap.add_argument("--prior-terminal", type=Path)
    ap.add_argument("--harness-root", type=Path)
    args = ap.parse_args(argv)
    try:
        observed = _strict_json(args.observed.read_bytes(), "observed hardware record")
        terminal = run_campaign_from_manifest(
            args.manifest, args.out, manifest_sha256=args.manifest_sha256,
            attempt=args.attempt, prior_terminal=args.prior_terminal,
            observed=observed, harness=args.harness_root,
        )
    except (RunnerError, A.AdapterStop, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(terminal, sort_keys=True))
    return 0 if terminal["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
