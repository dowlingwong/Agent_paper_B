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
import functools
import hashlib
import json
import math
import os
import pickle
import re
import select
import signal
import tempfile
import time
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping
from urllib.parse import urlparse

from r1.c3 import a4_live_binding as LB
from r1.c3.d3 import adapter as A
from r1.c3.d3.campaign_chunk import ChunkSpec, run_chunk
from r1.c3.d3.snapshots import SnapshotRecorder, config_sha256
from r1.c3.d3.summary import charged_runs_of
from r1.c3.d3_sidecar import D3SidecarPrior, SidecarLost, SidecarPinMismatch
from r1.harness import harness_root

SCHEMA = "paperb_a4_campaign_manifest/v2"
INTENT_SCHEMA = "paperb_a4_campaign_intent/v2"
TERMINAL_SCHEMA = "paperb_a4_campaign_terminal/v2"
STAGE = "4a"
AUDIT_K = 10
SEARCH_RUN_LIMIT_S = 600.0
MANAGER_REQUEST_TIMEOUT_S = 600.0
LIVE_ARMS = tuple(LB.LIVE_ARMS)  # ("F", "X", "L")
BINDING_FIELDS = ("x_model", "donor_counts", "folds", "seed_registry")
BINDING_ALIASES = {
    "x_model": ("x_model", "x_model_pin", "x_model_file"),
    "donor_counts": ("donor_counts", "donor_count_report", "donor_support"),
    "folds": ("folds", "folds_manifest"),
    "seed_registry": ("seed_registry", "seed_roster"),
}
DEFAULT_UNCLASSIFIED_STOP_CLASS = "unclassified_scientific"
SCIENTIFIC_STOP_CLASSES = frozenset({
    "digest_or_pin_drift", "pin_drift", "digest_drift", "input_mismatch", "leakage",
    "fallback_share", "limit_hit", "missing_audit_seed", "budget_stop",
    DEFAULT_UNCLASSIFIED_STOP_CLASS,
})
OPERATIONAL_STOP_CLASSES = frozenset({
    "operational", "service_lost", "transport_loss", "worker_environment",
})
INFRASTRUCTURE_RETRY_STOP_CLASSES = frozenset({"service_lost", "transport_loss"})
INFRASTRUCTURE_RETRY_CAUSES = (
    "SidecarLost", "ProposerTransportLoss", "TransportLoss", "InfrastructureStop",
)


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


def validate_bindings(a4: Mapping[str, Any], *, arm: str, pins: Mapping[str, Any]) -> dict[str, Any]:
    raw = a4.get("bindings")
    if not isinstance(raw, Mapping):
        raise RunnerError("a4.bindings is required (input files: X model, donor counts, folds, seed registry)")
    out: dict[str, dict[str, str]] = {}
    for canonical, aliases in BINDING_ALIASES.items():
        key = next((k for k in aliases if k in raw), None)
        if key is None:
            raise RunnerError(f"a4.bindings.{canonical} is required")
        entry = raw[key]
        if not isinstance(entry, Mapping):
            raise RunnerError(f"a4.bindings.{canonical} must be {{path, sha256}}")
        path = entry.get("path")
        if not isinstance(path, str) or not path.strip():
            raise RunnerError(f"a4.bindings.{canonical}.path must be a non-empty string")
        digest = _hex(entry.get("sha256"), f"a4.bindings.{canonical}.sha256")
        out[canonical] = {"path": path, "sha256": digest}
    if arm in ("F", "X"):
        xm = pins.get("x_model")
        if not isinstance(xm, Mapping) or out["x_model"]["sha256"] != xm.get("sha256"):
            raise RunnerError("a4.bindings.x_model.sha256 differs from a4.pins.x_model.sha256")
    return out


def verify_binding_files(info: "ValidatedManifest") -> dict[str, dict[str, str]]:
    """Hash every pinned input file at the start of a campaign attempt."""
    verified: dict[str, dict[str, str]] = {}
    bindings = info.binding.get("bindings") if isinstance(info.binding, Mapping) else None
    if not isinstance(bindings, Mapping):
        raise RunnerError("validated manifest has no input binding files")
    for field in BINDING_FIELDS:
        entry = bindings.get(field)
        if not isinstance(entry, Mapping):
            raise RunnerError(f"input binding {field} is missing")
        path_str = entry.get("path")
        expected = entry.get("sha256")
        if not isinstance(path_str, str) or not path_str:
            raise RunnerError(f"input binding {field} has no path")
        if not isinstance(expected, str) or not _HEX64.fullmatch(expected):
            raise RunnerError(f"input binding {field} has no 64-hex sha256")
        path = _resolve_pin_path(path_str, info.base_dir)
        try:
            raw = path.read_bytes()
        except OSError as exc:
            raise RunnerError(f"input binding file {field} unavailable at {path}: {exc}") from exc
        actual = hashlib.sha256(raw).hexdigest()
        if actual != expected:
            raise RunnerError(f"input binding file {field} sha256 {actual} differs from pinned {expected} at {path}")
        verified[field] = {"path": str(path.resolve()), "sha256": actual}
    return verified


def classify_stop_class(error: Any = None, exception: BaseException | None = None) -> str:
    """Return the class recorded where the STOP was raised; never infer it from text.

    An unknown exception/class is scientific and requires a Science decision.
    """
    exc = exception if exception is not None else (error if isinstance(error, BaseException) else None)
    if isinstance(exc, ScienceStop):
        return exc.stop_class
    if isinstance(exc, WorkerLimitHit):
        return "limit_hit"
    if isinstance(exc, BudgetStop):
        return "budget_stop"
    if exc is not None:
        cls = getattr(exc, "stop_class", None)
        if isinstance(cls, str) and cls.strip():
            return cls.strip()
        if isinstance(exc, SidecarLost):
            return "service_lost"
        if isinstance(exc, SidecarPinMismatch):
            return "digest_or_pin_drift"
    return DEFAULT_UNCLASSIFIED_STOP_CLASS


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
    """Track actual in-campaign use and stop synchronously before the next operation.

    Before an operation the guard reserves the largest possible duration of that operation
    (600 s for a search run, the pinned LLM request timeout for a request), never the
    duration of the previous operation.  The first operation is therefore bounded too.
    """

    def __init__(self, limits: Mapping[str, Any] | None, attempt: int,
                 prior_usage: Mapping[str, Any] | None = None,
                 deadline_monotonic: float | None = None):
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
        self.deadline = None if deadline_monotonic is None else float(deadline_monotonic)
        if self.deadline is not None and not math.isfinite(self.deadline):
            raise RunnerError("pair-hours deadline must be finite")
        self.last_operation_s = 0.0
        self.enabled = bool(limits)
        timeout = limits.get("manager_request_timeout_s", MANAGER_REQUEST_TIMEOUT_S)
        if not _is_finite(timeout) or float(timeout) <= 0:
            raise RunnerError("limits.manager_request_timeout_s must be positive and finite")
        self.request_timeout_s = float(timeout)

    def elapsed_hours(self) -> float:
        return self.prior_hours + (time.monotonic() - self.started) / 3600.0

    def _reserve_hours(self, operation: str) -> float:
        if operation == "worker_run":
            return SEARCH_RUN_LIMIT_S / 3600.0
        if operation == "manager_request":
            return self.request_timeout_s / 3600.0
        return 0.0

    def check(self, operation: str) -> None:
        if not self.enabled:
            return
        if self.max_requests is not None and operation == "manager_request":
            if self.requests + 1 > int(self.max_requests):
                raise BudgetStop("manager_requests")
        if self.max_runs is not None and operation == "worker_run":
            if self.runs + 1 > int(self.max_runs):
                raise BudgetStop("charged_runs")
        if self.deadline is not None:
            room = self._reserve_hours(operation)
            remaining_hours = (self.deadline - time.monotonic()) / 3600.0
            if remaining_hours <= 0 or remaining_hours + 1e-12 < room:
                raise BudgetStop("pair_hours")
        elif self.max_hours is not None:
            limit = float(self.max_hours)
            room = self._reserve_hours(operation)
            if limit <= 0 or self.elapsed_hours() + room > limit + 1e-12:
                raise BudgetStop("pair_hours")

    def charge(self, operation: str, seconds: float, count: int = 1) -> None:
        if not self.enabled:
            return
        self.last_operation_s = max(0.0, float(seconds))
        if operation == "manager_request":
            self.requests += int(count)
        elif operation == "worker_run":
            self.runs += int(count)


class _RequestMeter:
    """Debit every LLM send before it is dispatched; cap sends per campaign."""

    def __init__(self, guard: BudgetGuard, max_sends: int | None):
        self.guard = guard
        self.max_sends = None if max_sends is None else int(max_sends)
        self.sent = 0
        self.last_seed: int | None = None

    def before_send(self) -> None:
        if self.max_sends is not None and self.sent >= self.max_sends:
            raise BudgetStop("manager_requests")
        self.guard.check("manager_request")
        self.guard.charge("manager_request", 0.0, 1)
        self.sent += 1

    def after_send(self, seconds: float) -> None:
        if self.guard.enabled:
            self.guard.last_operation_s = max(0.0, float(seconds))


class _MeteredLLM:
    """Wrap the proposer client below the frozen harness retry loop."""

    def __init__(self, inner: Any, meter: _RequestMeter):
        self._inner = inner
        self._meter = meter
        original = getattr(inner, "invoke", None)
        if callable(original):
            @functools.wraps(original)
            def invoke(*args, **kwargs):
                if type(kwargs.get("seed")) is int:
                    self._meter.last_seed = kwargs["seed"]
                self._meter.before_send()
                t0 = time.monotonic()
                try:
                    return original(*args, **kwargs)
                finally:
                    self._meter.after_send(time.monotonic() - t0)
            self.invoke = invoke

    def __getattr__(self, name: str):
        if name in ("_inner", "_meter") or name.startswith("__"):
            raise AttributeError(name)
        inner = self.__dict__.get("_inner")
        if inner is None:
            raise AttributeError(name)
        return getattr(inner, name)


class _BudgetedManager:
    """Check and charge every proposer send (the harness calls ``propose_next_trial``)."""

    def __init__(self, inner: Any, guard: BudgetGuard,
                 max_sends: int | None = A.LLM_CAP,
                 record_sends: Callable[[Any, dict], None] | None = None):
        self._inner = inner
        self._guard = guard
        self._max_sends = max_sends
        self._meter = _RequestMeter(guard, max_sends)
        self._metered = False
        # Deterministic managers make no LLM send; the harness does not charge them.
        self._deterministic = bool(getattr(inner, "deterministic", False))
        resolve = getattr(inner, "_resolve_llm", None)
        # The harness uses an injected client directly and resolves one only without it.
        if self._deterministic:
            pass
        elif getattr(inner, "_injected_llm", None) is not None:
            try:
                inner._injected_llm = _MeteredLLM(inner._injected_llm, self._meter)
                self._metered = True
            except Exception:
                self._metered = False
        elif callable(resolve):
            def wrapped_resolve(*args, **kwargs):
                if type(kwargs.get("seed")) is int:
                    self._meter.last_seed = kwargs["seed"]
                llm = resolve(*args, **kwargs)
                return _MeteredLLM(llm, self._meter) if llm is not None else llm
            try:
                inner._resolve_llm = wrapped_resolve
                self._metered = True
            except Exception:
                self._metered = False
        call = inner.propose_next_trial

        # wraps() keeps the signature: the harness reads it to see whether the manager
        # takes ``revision_feedback``.
        @functools.wraps(call)
        def propose_next_trial(*args, **kwargs):
            if self._deterministic:
                return call(*args, **kwargs)
            if self._metered:
                before = self._meter.sent
                try:
                    return call(*args, **kwargs)
                except Exception:
                    raise  # the harness records these attempts itself
                except BaseException as exc:
                    # A ceiling passes the harness retry loop without its attempt log:
                    # the sends already made for this proposal are recorded here.
                    sends = self._meter.sent - before
                    if sends > 0 and record_sends is not None:
                        record_sends(args[0] if args else kwargs.get("status"), {
                            "error_type": type(exc).__name__,
                            "error": "ended before a reply was accepted",
                            "transport_attempts": [
                                {"attempt": i, "error_class": "reply_not_accepted"}
                                for i in range(1, sends + 1)],
                            "seed": self._meter.last_seed})
                    raise
            if self._meter.max_sends is not None \
                    and self._meter.sent >= self._meter.max_sends:
                raise BudgetStop("manager_requests")
            guard.check("manager_request")
            guard.charge("manager_request", 0.0, 1)
            self._meter.sent += 1
            t0 = time.monotonic()
            extra_requests = 0
            try:
                return call(*args, **kwargs)
            except Exception as exc:
                attempts = getattr(exc, "llm_call_attempts", None)
                if isinstance(attempts, list):
                    extra_requests = max(0, max(1, len(attempts)) - 1)
                raise
            finally:
                elapsed = time.monotonic() - t0
                if extra_requests:
                    guard.charge("manager_request", elapsed, extra_requests)
                    self._meter.sent += extra_requests
                else:
                    self._meter.after_send(elapsed)

        self.propose_next_trial = propose_next_trial

    def __getattr__(self, name: str):
        return getattr(self._inner, name)


class _SearchLimitWorker:
    """Wrap a worker with a hard wall-clock limit measured by this wrapper.

    Each ``run_trial`` / ``run_trial_at_seed`` call runs in its own child process
    group.  The parent measures wall clock with ``time.monotonic``; a call that has
    not returned within ``limit_s`` is ended by killing its process group and raises
    ``WorkerLimitHit``.  A late success and a late exception also raise
    ``WorkerLimitHit``.  No failure-message text and no private worker attribute is
    trusted or modified.
    """

    def __init__(self, inner: Any, limit_s: float | None = None,
                 train_seed: int | None = None, split_seed: int | None = None):
        self._inner = inner
        self._limit_s = float(SEARCH_RUN_LIMIT_S if limit_s is None else limit_s)
        if not math.isfinite(self._limit_s) or self._limit_s <= 0:
            raise RunnerError("search run limit must be positive and finite")
        self._record_train_seed = train_seed
        self._record_split_seed = split_seed

    def __getattr__(self, name: str):
        return getattr(self._inner, name)

    def _kill_group(self, pid: int) -> None:
        try:
            os.killpg(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError, OSError):
            pass
        try:
            os.kill(pid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError, OSError):
            pass

    @staticmethod
    def _group_state(pid: int) -> str:
        """Return 'empty', 'alive', or 'uncertain' for process group *pid*."""
        try:
            os.killpg(int(pid), 0)
            return "alive"
        except ProcessLookupError:
            return "empty"
        except (PermissionError, OSError):
            return "uncertain"

    @staticmethod
    def _picklable_state(obj: Any) -> dict:
        state: dict = {}
        try:
            raw = dict(vars(obj))
        except TypeError:
            return state
        for key, value in raw.items():
            if key.startswith("__"):
                continue
            try:
                pickle.dumps(value)
            except Exception:
                continue
            state[key] = value
        return state

    @staticmethod
    def _apply_state(obj: Any, before: Mapping[str, Any], after: Mapping[str, Any]) -> None:
        try:
            current = vars(obj)
        except TypeError:
            return
        for key, value in after.items():
            if key not in before:
                current[key] = value
                continue
            old = before[key]
            try:
                same = bool(old == value)
            except Exception:
                same = False
            if not same:
                current[key] = value

    def _reap_without_blocking(self, pid: int, *, tries: int = 25) -> None:
        for _ in range(tries):
            try:
                done, _status = os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                return
            if done == pid:
                return
            time.sleep(0.002)

    def _end_unconfirmed_child(self, pid: int, *, wait_s: float = 5.0) -> bool:
        """KILL a child whose handshake failed; True once it and its group are gone."""
        until = time.monotonic() + wait_s
        reaped = False
        while True:
            self._kill_group(pid)
            if not reaped:
                try:
                    reaped = os.waitpid(pid, os.WNOHANG)[0] == pid
                except ChildProcessError:
                    reaped = True
            if reaped and self._group_state(pid) == "empty":
                return True
            if time.monotonic() >= until:
                return False
            time.sleep(0.005)

    def _record_seed(self, result: Any, method: str,
                     kwargs: Mapping[str, Any]) -> Any:
        if not hasattr(result, "extra"):
            return result
        if method == "run_trial_at_seed":
            train_seed = kwargs.get("train_seed", self._record_train_seed)
            split_seed = kwargs.get("split_seed", self._record_split_seed)
        else:
            train_seed = self._record_train_seed
            split_seed = self._record_split_seed
        extra = dict(getattr(result, "extra", None) or {})
        if extra.get("training_seed") is None and train_seed is not None:
            extra["training_seed"] = int(train_seed) if isinstance(train_seed, int) else train_seed
        if extra.get("split_seed") is None and split_seed is not None:
            extra["split_seed"] = int(split_seed) if isinstance(split_seed, int) else split_seed
        try:
            return replace(result, extra=extra)
        except Exception:
            try:
                result.extra = extra
            except Exception:
                pass
            return result

    def _call_with_deadline(self, method: str, *args, **kwargs):
        before_state = self._picklable_state(self._inner)
        fd, tmp_name = tempfile.mkstemp(prefix="a4-run-", suffix=".pickle")
        os.close(fd)
        handshake_r, handshake_w = os.pipe()
        started = time.monotonic()
        try:
            pid = os.fork()
        except OSError:
            os.close(handshake_r)
            os.close(handshake_w)
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise RunnerError("worker call process could not be created")
        if pid == 0:
            os.close(handshake_r)
            try:
                os.setsid()
            except OSError:
                try:
                    os.write(handshake_w, b"setsid_fail")
                except OSError:
                    pass
                os._exit(1)
            try:
                os.write(handshake_w, b"ok")
            except OSError:
                os._exit(1)
            os.close(handshake_w)
            try:
                result = getattr(self._inner, method)(*args, **kwargs)
                result = self._record_seed(result, method, kwargs)
                after = self._picklable_state(self._inner)
                payload: tuple = ("ok", result, after)
                try:
                    pickle.dumps(payload)
                except Exception:
                    payload = ("ok_unpicklable", type(result).__name__)
            except BaseException as exc:  # noqa: BLE001 - propagated to the parent
                after = self._picklable_state(self._inner)
                try:
                    payload = ("err", exc, after)
                    pickle.dumps(payload)
                except Exception:
                    attrs: dict = {}
                    status = getattr(exc, "status_code", None)
                    if isinstance(status, int) and not isinstance(status, bool):
                        attrs["status_code"] = status
                    response = getattr(exc, "response", None)
                    rstatus = getattr(response, "status_code", None)
                    if isinstance(rstatus, int) and not isinstance(rstatus, bool):
                        attrs["response_status_code"] = rstatus
                    stop_cls = getattr(exc, "stop_class", None)
                    if isinstance(stop_cls, str) and stop_cls.strip():
                        attrs["stop_class"] = stop_cls.strip()
                    attempts = getattr(exc, "llm_call_attempts", None)
                    if isinstance(attempts, list):
                        safe_attempts = []
                        for attempt_row in attempts:
                            if isinstance(attempt_row, Mapping):
                                row = {k: v for k, v in attempt_row.items()
                                       if isinstance(k, str) and isinstance(v, (str, int, float, bool, type(None)))}
                                safe_attempts.append(row)
                        attrs["llm_call_attempts"] = safe_attempts
                    try:
                        payload = ("err_proxy", type(exc).__name__, str(exc), attrs, after)
                        pickle.dumps(payload)
                    except Exception:
                        payload = ("err_unpicklable", type(exc).__name__, str(exc))
            try:
                with open(tmp_name, "wb") as fh:
                    pickle.dump(payload, fh, protocol=pickle.HIGHEST_PROTOCOL)
                    fh.flush()
                    os.fsync(fh.fileno())
            except BaseException:
                pass
            os._exit(0)
        os.close(handshake_w)
        deadline = started + self._limit_s
        handshake = b""
        try:
            try:
                wait_s = max(0.0, deadline - time.monotonic())
                ready, _, _ = select.select([handshake_r], [], [], wait_s)
                handshake = os.read(handshake_r, 32) if ready else b""
            except BaseException:
                ended = self._end_unconfirmed_child(pid)
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
                raise WorkerLimitHit("search run handshake failed"
                                     + ("" if ended else "; child end not confirmed")) from None
        finally:
            try:
                os.close(handshake_r)
            except OSError:
                pass
        if handshake != b"ok":
            # The call may not have its own group: end the child itself and confirm it.
            ended = self._end_unconfirmed_child(pid)
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise WorkerLimitHit("search run process group could not be created"
                                 + ("" if ended else "; child end not confirmed"))

        timed_out = False
        status = None
        while True:
            try:
                done_pid, status = os.waitpid(pid, os.WNOHANG)
            except ChildProcessError:
                done_pid, status = pid, 0
                break
            now = time.monotonic()
            if done_pid == pid:
                break
            if now >= deadline:
                timed_out = True
                self._kill_group(pid)
                self._reap_without_blocking(pid)
                break
            time.sleep(min(0.005, max(0.0, deadline - now)))
        elapsed = time.monotonic() - started
        after_deadline = timed_out or elapsed > self._limit_s or time.monotonic() >= deadline

        state = self._group_state(pid)
        survivor = state == "alive" or state == "uncertain"
        if survivor:
            self._kill_group(pid)
            self._reap_without_blocking(pid)
            end_state = self._group_state(pid)
            for _ in range(50):
                if end_state == "empty":
                    break
                time.sleep(0.002)
                end_state = self._group_state(pid)
            if end_state != "empty":
                # The end of the process group could not be confirmed: STOP.
                try:
                    os.unlink(tmp_name)
                except OSError:
                    pass
                if after_deadline:
                    raise WorkerLimitHit(f"search run process group did not terminate after {self._limit_s:g}s")
                raise ScienceStop(DEFAULT_UNCLASSIFIED_STOP_CLASS,
                                  "worker process group could not be terminated")
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            if after_deadline:
                raise WorkerLimitHit(f"search run exceeded {self._limit_s:g}s wall clock")
            raise ScienceStop(DEFAULT_UNCLASSIFIED_STOP_CLASS,
                              "worker call left processes alive in its group")

        try:
            raw = Path(tmp_name).read_bytes()
        except OSError:
            raw = b""
        finally:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
        if timed_out or elapsed > self._limit_s:
            raise WorkerLimitHit(f"search run exceeded {self._limit_s:g}s wall clock")
        if not raw:
            raise RunnerError(f"worker call {method} ended without a result")
        try:
            payload = pickle.loads(raw)
        except Exception as exc:
            raise RunnerError(f"worker call {method} returned an unreadable result") from exc
        if not isinstance(payload, tuple) or not payload:
            raise RunnerError("worker call returned an invalid payload")
        kind = payload[0]
        if kind == "ok":
            if len(payload) > 2 and isinstance(payload[2], Mapping):
                self._apply_state(self._inner, before_state, payload[2])
            return payload[1]
        if kind == "ok_unpicklable":
            raise RunnerError(f"worker call {method} returned an unpicklable {payload[1]}")
        if kind == "err":
            if len(payload) > 2 and isinstance(payload[2], Mapping):
                self._apply_state(self._inner, before_state, payload[2])
            exc = payload[1]
            if isinstance(exc, BaseException):
                raise exc
            raise RunnerError("worker call returned an invalid exception object")
        if kind == "err_proxy":
            name, text, attrs = str(payload[1]), str(payload[2]), payload[3]
            if len(payload) > 4 and isinstance(payload[4], Mapping):
                self._apply_state(self._inner, before_state, payload[4])
            cls = type(name, (Exception,), {})
            exc = cls(text)
            if isinstance(attrs, Mapping):
                if "status_code" in attrs:
                    setattr(exc, "status_code", attrs["status_code"])
                if "response_status_code" in attrs:
                    exc.response = type("Response", (), {"status_code": attrs["response_status_code"]})()
                if "llm_call_attempts" in attrs:
                    setattr(exc, "llm_call_attempts", attrs["llm_call_attempts"])
                if "stop_class" in attrs:
                    setattr(exc, "stop_class", attrs["stop_class"])
            raise exc
        if kind == "err_unpicklable":
            raise RunnerError(f"worker call raised {payload[1]}: {payload[2]}")
        raise RunnerError("worker call returned an unknown payload")

    def run_trial(self, *args, **kwargs):
        return self._call_with_deadline("run_trial", *args, **kwargs)

    def run_trial_at_seed(self, *args, **kwargs):
        if not hasattr(self._inner, "run_trial_at_seed"):
            raise AttributeError("run_trial_at_seed")
        return self._call_with_deadline("run_trial_at_seed", *args, **kwargs)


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


def _jsonl_objects_or_none(path: Path) -> list[dict] | None:
    if not Path(path).is_file():
        return None
    try:
        out: list[dict] = []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            obj = json.loads(line)
            if not isinstance(obj, dict):
                return None
            out.append(obj)
        return out
    except (OSError, UnicodeDecodeError, ValueError):
        return None


def _summary_int(path: Path, field: str) -> int | None:
    if not Path(path).is_file():
        return None
    try:
        doc = _strict_json(Path(path).read_bytes(), "chunk summary")
    except (OSError, RunnerError):
        return None
    value = doc.get(field) if isinstance(doc, Mapping) else None
    return value if type(value) is int and value >= 0 else None


def _event_attempt_count(event: Mapping[str, Any]) -> int:
    payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
    attempts = payload.get("transport_attempts")
    return max(1, len(attempts)) if isinstance(attempts, list) and attempts else 1


def _event_retry_extra_sends(events: list[dict], *, end: int | None = None) -> int:
    total = 0
    subset = events if end is None else events[:end + 1]
    for event in subset:
        if event.get("event_type") != "llm_call":
            continue
        total += _event_attempt_count(event) - 1
    return total


def _event_request_count(events: list[dict]) -> int:
    total = 0
    for event in events:
        if event.get("event_type") in ("llm_call", "llm_call_failed"):
            total += _event_attempt_count(event)
    return total


def _event_requests_after_last_decision(events: list[dict]) -> int:
    last = max((i for i, e in enumerate(events) if e.get("event_type") == "control_decision"),
               default=-1)
    return _event_request_count(events[last + 1:])


def _event_worker_runs(events: list[dict]) -> int:
    """Charged runs from the event record alone.

    A finished worker step is one run, except an edit rejected before the worker; a verify
    decision adds two runs per pair.
    """
    total = 0
    for event in events:
        payload = event.get("payload") if isinstance(event.get("payload"), Mapping) else {}
        etype = event.get("event_type")
        if etype == "worker_finished":
            total += 1
        elif etype == "decision_made":
            total -= payload.get("failure_category") == "proposal_precondition_failed"
        elif etype == "control_decision":
            if payload.get("epoch") == "E2" and payload.get("action") == "verify":
                total += 2 * A.VERIFY_RUNS
    return total


def _a4_ledger_max_llm_calls(rows: list[dict] | None) -> int | None:
    if rows is None:
        return None
    used = 0
    for obj in rows:
        record = obj.get("record", obj)
        if not isinstance(record, Mapping):
            return None
        charges = record.get("charges")
        if isinstance(charges, Mapping):
            value = charges.get("llm_calls_used")
            if type(value) is int and value >= 0:
                used = max(used, value)
    return used


def _source_values(sources: Mapping[str, int | None]) -> tuple[bool, Any]:
    known = [(name, value) for name, value in sources.items() if type(value) is int and value >= 0]
    ok = len(known) >= 2 and len({value for _, value in known}) == 1
    if ok:
        return True, known[0][1]
    if known:
        return False, known[0][1]
    return False, "unknown"


def measure_spending_and_exposure(campaign_dir: Path | str | None,
                                  chunk_summary_path: Path | str | None) -> tuple[dict, dict]:
    """Reconcile terminal spending from records and measure what happened.

    Two independent record counts are required for each spending field before
    ``reconciled`` is true; both counts are stored under ``counts``.  Any
    unreadable or missing record stream marks exposure unknown (or spending not
    reconciled), never as a literal zero/true.
    """
    cdir = Path(campaign_dir) if campaign_dir is not None else None
    cdir_exists = bool(cdir is not None and cdir.is_dir())

    def _file(name: str) -> Path | None:
        return (cdir / name) if cdir is not None else None

    ledger_path = _file("ledger.jsonl")
    events_path = _file("events.jsonl")
    a4_path = _file("a4_ledger.jsonl")
    ledger = _jsonl_objects_or_none(ledger_path) if ledger_path is not None else None
    events = _jsonl_objects_or_none(events_path) if events_path is not None else None
    a4_rows = _jsonl_objects_or_none(a4_path) if a4_path is not None else None
    summary_path = Path(chunk_summary_path) if chunk_summary_path is not None else None
    summary_wr = _summary_int(summary_path, "worker_runs") if summary_path is not None else None
    summary_mr = _summary_int(summary_path, "llm_calls") if summary_path is not None else None

    worker_sources: dict[str, int | None] = {}
    if summary_wr is not None:
        worker_sources["chunk_summary.worker_runs"] = summary_wr
    if events is not None:
        worker_sources["events.worker_runs"] = _event_worker_runs(events)
    if ledger is not None:
        try:
            worker_sources["campaign_ledger.charged_runs"] = sum(charged_runs_of(r) for r in ledger)
        except (AttributeError, TypeError, ValueError):
            worker_sources["campaign_ledger.charged_runs"] = None  # malformed: not reconciled
    elif cdir_exists and events is not None:
        worker_sources["campaign_ledger.charged_runs"] = 0

    manager_sources: dict[str, int | None] = {}
    extra_all = _event_retry_extra_sends(events) if events is not None else 0
    if summary_mr is not None:
        # Chunk summary counts answered proposals; add the extra sends of successful
        # transport retries so every manager source uses the send definition.
        manager_sources["chunk_summary.llm_calls"] = summary_mr + (
            extra_all if events is not None else 0)
    if events is not None:
        manager_sources["events.llm_call_attempts"] = _event_request_count(events)
    # The action ledger counts requests up to its last row; requests after the last
    # decision (a lost proposer, a final edit without effect) exist only as events.
    a4_max = _a4_ledger_max_llm_calls(a4_rows) if a4_rows is not None else None
    tail = _event_requests_after_last_decision(events) if events is not None else 0
    if a4_max is not None:
        if events is not None:
            last = max((i for i, e in enumerate(events)
                        if e.get("event_type") == "control_decision"), default=-1)
            extra_before = _event_retry_extra_sends(events, end=last) if last >= 0 \
                else _event_retry_extra_sends(events, end=-1)
        else:
            extra_before = 0
        manager_sources["a4_ledger.llm_calls_used"] = a4_max + extra_before + tail
    elif cdir_exists and events is not None:
        manager_sources["a4_ledger.llm_calls_used"] = tail

    wr_ok, wr_value = _source_values(worker_sources)
    mr_ok, mr_value = _source_values(manager_sources)
    spending = {
        "worker_runs": wr_value,
        "manager_requests": mr_value,
        "counts": {
            "worker_runs": dict(worker_sources),
            "manager_requests": dict(manager_sources),
        },
        "reconciled_checks": {"worker_runs": bool(wr_ok), "manager_requests": bool(mr_ok)},
        "reconciled": bool(wr_ok and mr_ok),
    }
    if events is not None:
        prompts = _event_request_count(events)
        replies = sum(1 for event in events if event.get("event_type") == "llm_call")
        results = sum(1 for event in events if event.get("event_type") == "worker_finished")
        exposure: dict[str, Any] = {
            "known": True, "source": "events.jsonl",
            "prompts_sent": int(prompts), "model_replies": int(replies),
            "worker_results": int(results),
            "scientific_exposure": int(prompts + replies + results),
            "scientific_access": bool(prompts or replies or results),
        }
    else:
        exposure = {
            "known": False, "source": "events.jsonl",
            "prompts_sent": "unknown", "model_replies": "unknown",
            "worker_results": "unknown", "scientific_exposure": "unknown",
            "scientific_access": "unknown",
        }
    return spending, exposure


def _verified_spending(prior: Mapping[str, Any]) -> bool:
    if prior.get("spending_reconciled") is not True:
        return False
    spending = prior.get("spending")
    if not isinstance(spending, Mapping) or spending.get("reconciled") is not True:
        return False
    counts = spending.get("counts")
    if not isinstance(counts, Mapping):
        return False
    for field in ("worker_runs", "manager_requests"):
        entry = counts.get(field)
        if not isinstance(entry, Mapping) or len(entry) < 2:
            return False
        values = list(entry.values())
        if any(type(value) is not int or value < 0 for value in values):
            return False
        if len(set(values)) != 1:
            return False
        if spending.get(field) != values[0]:
            return False
    return True


def _exposure_measured_zero(prior: Mapping[str, Any]) -> bool:
    if prior.get("scientific_access") is not False:
        return False
    if type(prior.get("scientific_exposure")) is not int or prior.get("scientific_exposure") != 0:
        return False
    exposure = prior.get("exposure")
    if isinstance(exposure, Mapping):
        if exposure.get("known") is not True:
            return False
        for field in ("prompts_sent", "model_replies", "worker_results"):
            if type(exposure.get(field)) is not int or exposure.get(field) != 0:
                return False
        if exposure.get("scientific_exposure") not in (None, 0):
            return False
        return True
    if type(exposure) is int and exposure == 0:
        return prior.get("exposure_measured") is True or prior.get("measured_exposure") is True
    return False


def _remaining_cpu_minutes(remaining: Mapping[str, Any]) -> float | None:
    for key, scale in (("cpu_minutes", 1.0), ("remaining_cpu_minutes", 1.0),
                       ("cpu_seconds", 1.0 / 60.0), ("remaining_cpu_seconds", 1.0 / 60.0)):
        value = remaining.get(key)
        if _is_finite(value):
            return float(value) * scale
    return None


def _operation_bound_cpu_minutes(prior: Mapping[str, Any]) -> float | None:
    candidates = [
        prior.get("operation_bound_cpu_minutes"), prior.get("cpu_minutes_bound"),
        prior.get("required_cpu_minutes"), prior.get("operation_bound"),
    ]
    for candidate in candidates:
        if _is_finite(candidate):
            return float(candidate)
        if isinstance(candidate, Mapping):
            minutes = _remaining_cpu_minutes(candidate)
            if minutes is not None:
                return minutes
    return None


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


def _evidence_named(prior: Mapping[str, Any]) -> bool:
    explicit = prior.get("infrastructure_cause") or prior.get("evidence") or prior.get("error")
    if isinstance(explicit, str) and explicit.strip():
        return any(explicit.startswith(cause) for cause in INFRASTRUCTURE_RETRY_CAUSES)
    if isinstance(explicit, Mapping) and explicit:
        return True
    return False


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
    is_recon = prior.get("schema") == reconciliation_schema
    if is_recon:
        process = prior.get("process")
        if prior.get("counts_as") != "lost_attempt" or not isinstance(process, Mapping)                 or process.get("alive") is not False or prior.get("status") != "INFRASTRUCTURE_STOP"                 or prior.get("retry_allowed") is not True:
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
    job_id = prior.get("job_id") or prior.get("scheduler_job_id") or prior.get("intent_job_id")
    cpu_retry = stop_class in ("cpu_admission_retry", "cpu_admission_refusal")
    if cpu_retry:
        # R1-BC-CPU-ADMISSION-RETRY: measured zero exposure and remaining budget >= bound.
        if not _exposure_measured_zero(prior):
            raise RunnerError("CPU admission retry lacks measured zero exposure")
        remaining = prior.get("remaining_budget") if isinstance(prior.get("remaining_budget"), Mapping) \
            else prior.get("budget_remaining")
        bound = _operation_bound_cpu_minutes(prior)
        if not isinstance(remaining, Mapping) or not remaining or bound is None or bound <= 0:
            raise RunnerError("CPU admission retry lacks a remaining budget or operation bound")
        if bound > 15.0 + 1e-12:
            raise RunnerError("CPU admission retry operation bound exceeds 15 CPU minutes")
        remaining_minutes = _remaining_cpu_minutes(remaining)
        if remaining_minutes is None or remaining_minutes + 1e-12 < bound:
            raise RunnerError("CPU admission retry remaining budget is below the operation bound")
        if not isinstance(prior.get("operation_key"), str) or not prior.get("operation_key").strip():
            raise RunnerError("CPU admission retry lacks its operation key")
        if prior.get("status") not in ("INFRASTRUCTURE_STOP", "STOP") or prior.get("retry_allowed") is not True:
            raise RunnerError("CPU admission retry prior state is not eligible")
        if prior.get("retry_kind") not in (None, "cpu_admission") or prior.get("infrastructure_retry_used") is True:
            raise RunnerError("CPU admission retry cannot be combined with another retry")
        if not isinstance(job_id, str) or not job_id.strip():
            raise RunnerError("prior attempt lacks its launcher job id")
        if not _verified_spending(prior):
            raise RunnerError("prior attempt lacks reconciled spending with two independent counts")
        return prior
    if stop_class not in INFRASTRUCTURE_RETRY_STOP_CLASSES:
        raise RunnerError("prior attempt lacks a verified infrastructure stop class")
    if not _evidence_named(prior):
        raise RunnerError("prior attempt lacks named infrastructure evidence")
    if prior.get("status") != "INFRASTRUCTURE_STOP" or prior.get("retry_allowed") is not True:
        raise RunnerError("prior attempt was not an infrastructure STOP eligible for one retry")
    if prior.get("retry_kind") == "cpu_admission" or prior.get("cpu_admission_retry_used") is True:
        raise RunnerError("retry kinds cannot be combined")
    if not isinstance(job_id, str) or not job_id.strip():
        raise RunnerError("prior attempt lacks its launcher job id")
    if not _verified_spending(prior):
        raise RunnerError("prior attempt lacks reconciled spending with two independent counts")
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
                     prior_usage: Mapping[str, Any] | None = None,
                     runtime_state: dict | None = None,
                     pair_deadline_monotonic: float | None = None):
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
                        attempt, prior_usage, deadline_monotonic=pair_deadline_monotonic)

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
        wrapped = _SearchLimitWorker(inner, train_seed=int(seed), split_seed=int(seed))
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
        # L has no shadow calculations but every arm seals a shadow file so the audit
        # plan and audit runner bind the same three-arm campaign record uniformly.
        shadow_path.parent.mkdir(parents=True, exist_ok=True)
        shadow_path.touch(exist_ok=True)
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
        worker_obj = build_worker(node_dir, seed)
        kwargs = A.campaign_kwargs(d3_label, arm_obj, verify_runs=A.VERIFY_RUNS,
                                   verify_seed_base=A.VERIFY_SEED_BASE)

        def record_sends(status, payload):
            from autoresearch.control_plane.events import emit
            emit(event_store, campaign_id=campaign_id,
                 trial_id=f"{campaign_id}-trial-{int(status.budget_index):03d}",
                 event_type="llm_call_failed", payload=payload)

        kwargs.update({
            "node_spec": spec_node,
            "campaign_id": campaign_id,
            "manager_mode": "langgraph_manager",
            "memory_mode": A.MEMORY_MODE,
            "records_path": Path(campaign_dir) / "ledger.jsonl",
            "worker": worker_obj,
            "proposal_backend": (_BudgetedManager(build_manager(manifest, seed, spec.repetition), guard,
                                                  record_sends=record_sends)
                                 if guard.enabled else build_manager(manifest, seed, spec.repetition)),
            "event_store": event_store,
        })
        if capture is not None:
            capture.append(arm_obj)
        if runtime_state is not None:
            runtime_state.update({
                "recorder": recorder, "worker": worker_obj, "node_spec": spec_node,
                "campaign_dir": Path(campaign_dir),
            })

        def ended_on(rec):
            # A controller-requested E0 stop is a normal campaign end, not a missing
            # outcome: D.3's outcome table has no stopped row, while snapshots allow 'stop'.
            if getattr(rec, "controller_stopped", False):
                return "stop"
            return A._ended_on(rec, d3_label)

        return A.wrap(kwargs, recorder), ended_on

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


def _early_incumbent_config(recorder: Any) -> dict:
    config = dict(getattr(recorder, "start_config", None) or {})
    for row in recorder.trial_configs() if hasattr(recorder, "trial_configs") else []:
        if str(row.get("decision", "")).lower() in ("keep", "kept"):
            files = row.get("files")
            if isinstance(files, Mapping) and files:
                config = dict(files)
    return config


def _write_early_final(runtime_state: Mapping[str, Any] | None, cdir: Path,
                       final_path: Path) -> str | None:
    """Write a valid early-ended final snapshot from the last kept configuration."""
    if final_path.is_file():
        return None
    recorder = runtime_state.get("recorder") if isinstance(runtime_state, Mapping) else None
    if recorder is None:
        return "no_recorder"
    config = _early_incumbent_config(recorder)
    if not config:
        return "no_start_config"
    try:
        recorder.write_final_live(
            w_final=int(recorder.count), ended_on="stop",
            worker=runtime_state.get("worker"), node_spec=runtime_state.get("node_spec"),
            ledger_path=Path(cdir) / "ledger.jsonl", incumbent_config=config,
        )
        return None
    except Exception as exc:  # noqa: BLE001 - preserve the original stop
        return type(exc).__name__


def run_campaign_from_manifest(manifest_path: Path | str, out_dir: Path | str, *,
                               manifest_sha256: str, attempt: int = 1,
                               prior_terminal: Path | str | None = None,
                               observed: Mapping | None = None,
                               worker_factory: Callable[[Path, int], Any] | None = None,
                               manager_factory: Callable[[A.Manifest, int, int], Any] | None = None,
                               tokenizers: Mapping | None = None,
                               harness: Path | str | None = None,
                               apply_env: bool = True,
                               repo_root: Path | str | None = None,
                               job_id: str | None = None,
                               limits: Mapping[str, Any] | None = None,
                               prior_usage: Mapping[str, Any] | None = None,
                               pair_deadline: float | None = None) -> dict:
    """Run one §4A campaign attempt through the released D.3 chunk/recorder path.

    Manifest validation, launcher job id, input binding files, pin+cache+hardware
    preflight, retry admission and the absent attempt directory are checked before a
    directory is created.
    """
    if not isinstance(job_id, str) or not job_id.strip():
        raise RunnerError("launcher job_id is required; the campaign does not start without it")
    job_id = job_id.strip()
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
    if limits is not None and not isinstance(limits, Mapping):
        raise RunnerError("limits must be a mapping when supplied")
    if prior_usage is not None and not isinstance(prior_usage, Mapping):
        raise RunnerError("prior_usage must be a mapping when supplied")
    effective_limits = limits if limits is not None else info.doc.get("a4", {}).get("limits")
    effective_prior_usage = prior_usage if prior_usage is not None else info.doc.get("a4", {}).get("usage")

    root = Path(harness) if harness is not None else Path(harness_root())
    # Preflight before creating the attempt directory.
    _check_x_model_pin(info)
    verified_bindings = verify_binding_files(info)
    binding_verified = {**dict(info.binding), "bindings": verified_bindings}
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
               "a4_binding": binding_verified},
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
        "job_id": job_id, "binding": binding_verified, "started_utc": _utc_now(),
    }
    _write_exclusive_json(out / "intent.json", intent)
    chunk_dir = out / "chunk"
    cdir = chunk_dir / "campaigns" / info.campaign_id
    captured: list = []
    run_state: dict = {}
    factory = _make_a4_factory(
        info, constants, harness=root, apply_env=apply_env,
        manager_factory=manager_factory, worker_factory=worker_factory,
        tokenizers=tokenizers, capture=captured,
        attempt=attempt, limits=effective_limits,
        prior_usage=effective_prior_usage, runtime_state=run_state,
        pair_deadline_monotonic=pair_deadline,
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
    early_final_error = None
    if status != "COMPLETE":
        early_final_error = _write_early_final(run_state, cdir, final_path)
    arm_obj = captured[-1] if captured else None
    runs_path = cdir / "runs.jsonl"
    records_written = 0
    if runs_path.is_file():
        records_written = sum(1 for line in runs_path.read_text(encoding="utf-8").splitlines()
                              if line.strip())
    ledger_path = cdir / "a4_ledger.jsonl"
    spending, exposure = measure_spending_and_exposure(cdir, chunk_dir / "summary.json")
    recorder = run_state.get("recorder") if isinstance(run_state, Mapping) else None
    start_config = dict(getattr(recorder, "start_config", None) or {}) if recorder is not None else {}
    if not start_config and final_path.is_file():
        try:
            start_config = dict(_strict_json(final_path.read_bytes(), "final snapshot").get("start_config") or {})
        except (OSError, RunnerError):
            start_config = {}
    start_files_sha = config_sha256(start_config) if start_config else None
    ledger_sha = _sha256_file(ledger_path)
    shadow_sha = _sha256_file(cdir / "shadow.jsonl")
    terminal = {
        "schema": TERMINAL_SCHEMA, "status": status, "retry_allowed": bool(retry_allowed),
        "stop_class": stop_class, "error": error, "private_error_path": private_error,
        "out_dir": str(out), "manifest_path": str(mpath),
        "manifest_sha256": info.sha256, "attempt": attempt, "stage": STAGE,
        "arm": info.arm, "campaign_id": info.campaign_id, "task": info.task,
        "start_seed": info.start_seed, "repetition": info.repetition,
        "job_id": job_id,
        "spending_reconciled": bool(spending["reconciled"]),
        "spending": spending, "exposure": exposure,
        "scientific_exposure": exposure.get("scientific_exposure"),
        "scientific_access": exposure.get("scientific_access"),
        "early_final_error": early_final_error,
        "memory_mode": A.MEMORY_MODE, "W": A.W, "llm_cap": A.LLM_CAP,
        "verify_runs": A.VERIFY_RUNS, "verify_seed_base": A.VERIFY_SEED_BASE,
        "arm_order": list(info.arm_order), "audit_seeds": list(info.audit_seeds),
        "binding": binding_verified, "bindings": verified_bindings,
        "start_files_sha256": start_files_sha,
        "prediction_ledger_sha256": ledger_sha,
        "completed_utc": _utc_now(),
        "campaign_dir": str(cdir), "chunk_dir": str(chunk_dir),
        "records_written": int(records_written),
        "decide_calls": int(getattr(arm_obj, "decide_calls", 0) or 0),
        "ledger_entries": int(getattr(getattr(arm_obj, "ledger", None), "count", 0) or 0),
        "shadow_records": len(getattr(arm_obj, "shadow_records", []) or []),
        "ledger_sha256": ledger_sha,
        "forecast_ledger_sha256": ledger_sha,
        "harness_ledger_sha256": _sha256_file(cdir / "ledger.jsonl"),
        "shadow_sha256": shadow_sha,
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
    ap.add_argument("--job-id", required=True)
    args = ap.parse_args(argv)
    try:
        observed = _strict_json(args.observed.read_bytes(), "observed hardware record")
        terminal = run_campaign_from_manifest(
            args.manifest, args.out, manifest_sha256=args.manifest_sha256,
            attempt=args.attempt, prior_terminal=args.prior_terminal,
            observed=observed, harness=args.harness_root, job_id=args.job_id,
        )
    except (RunnerError, A.AdapterStop, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"STOP: {exc}")
        return 2
    print(json.dumps(terminal, sort_keys=True))
    return 0 if terminal["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
