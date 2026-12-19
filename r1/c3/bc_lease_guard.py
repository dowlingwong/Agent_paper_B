"""Canonical bounded lease-release, dead-man, admission, ledger and recovery module.

One implementation shared by the §4F launch binding (``b4f_guards``/``b4f_runner``)
and the D.3c budget guard/launch binding (``d3c_budget``/``d3c_launch_binding``).
Stage constants (caps, ``U_max``, reserves, host lists and release timings) are
passed in by the callers; none is copied here.

The module owns:

* bounded two-channel release: primary and fallback share one per-host deadline,
  and a multi-host release runs from one detection instant;
* one confirmation rule: a release counts only when primary or fallback confirms
  it; stalls and refusals stay unconfirmed, keeping the poller alive and the
  unit unsettled;
* the independent dead-man timer/poller, persisting STOP through a supplied hook
  before any release callback runs;
* the admission predicate (finite, non-negative projected cost, finite cap and
  reserve check, callbacks required, reconciled ledger required);
* ledger reconciliation across all durable attempt directories, refusing any
  directory without a terminal receipt or with unknown/duplicate/ambiguous state;
* recovery eligibility restricted to one explicit zero-exposure admission-failure
  receipt per start.

Pure Python standard library; no launch, lease, GPU or data read is performed.
"""
from __future__ import annotations

import json
import math
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

CANONICAL_SCHEMA = "bc_lease_guard/v1"
DEADMAN_SCHEMA = "bc_independent_deadman_release/v1"

TERMINAL_STATUSES = frozenset({
    "complete", "completed", "interrupted", "stopped", "failed",
    "admission_failed", "admission_failure", "budget_stop",
    "infrastructure_failure",
})
ZERO_EXPOSURE_COUNTERS = (
    ("proposer_requests", "no_proposer_request"),
    ("sidecar_requests", "no_sidecar_request"),
    ("campaign_ledger_records", "no_campaign_ledger_record"),
    ("data_reads", "no_data_read"),
    ("audit_reads", "no_audit_read"),
)


def utc(epoch: float) -> str:
    return datetime.fromtimestamp(float(epoch), tz=timezone.utc).isoformat(timespec="seconds")


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat(timespec="seconds")


def as_finite_float(value: Any) -> float | None:
    """Return a finite float or None; non-finite/unparsable values are untrusted."""
    try:
        x = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return x if math.isfinite(x) else None


def _confirmed(value: Any) -> bool:
    """One confirmation rule for every release channel.

    Only an explicit confirmation counts: ``True`` or a mapping with
    ``released: True``. A refusal, an error or a stall is unconfirmed.
    """
    if value is True:
        return True
    if isinstance(value, Mapping):
        return value.get("released") is True
    return False


def bounded_release_call(fn: Callable[[], Any], timeout_s: float) -> dict[str, Any]:
    """Run one release channel for at most ``timeout_s`` seconds."""
    result: dict[str, Any] = {}

    def worker() -> None:
        try:
            result["value"] = fn()
        except Exception as exc:  # pragma: no cover - fault path
            result["error"] = f"{type(exc).__name__}: {exc}"

    thread = threading.Thread(target=worker, daemon=True)
    started = time.monotonic()
    thread.start()
    thread.join(max(0.0, float(timeout_s)))
    elapsed = time.monotonic() - started
    if thread.is_alive():
        return {"released": False, "confirmed": False, "stalled": True,
                "bounded": True, "elapsed_s": elapsed,
                "timeout_s": float(timeout_s)}
    if "error" in result:
        return {"released": False, "confirmed": False, "stalled": False,
                "bounded": True, "elapsed_s": elapsed, "error": result["error"]}
    value = result.get("value")
    released = _confirmed(value)
    return {"released": bool(released), "confirmed": bool(released),
            "stalled": False, "bounded": True, "elapsed_s": elapsed,
            "timeout_s": float(timeout_s), "value": value}


def _two_channel_until(
        primary_fn: Callable[[], Any],
        fallback_fn: Callable[[], Any] | None,
        deadline: float,
        timeout_s: float) -> dict[str, Any]:
    """Run primary then fallback from one shared per-host deadline."""
    bound = max(0.0, float(timeout_s))
    has_fallback = fallback_fn is not None
    primary_budget = bound / 2.0 if has_fallback else bound
    primary = bounded_release_call(
        primary_fn, min(primary_budget, max(0.0, deadline - time.monotonic())))
    if primary.get("released"):
        return {"released": True, "confirmed": True, "channel": "primary",
                "primary": primary, "fallback": None,
                "fallback_stalled_at_bound": False,
                "attempts": [{"channel": "primary", **primary}],
                "timeout_s": bound}
    if fallback_fn is None:
        return {"released": False, "confirmed": False, "channel": "primary",
                "primary": primary, "fallback": None,
                "fallback_stalled_at_bound": False,
                "attempts": [{"channel": "primary", **primary}],
                "timeout_s": bound}
    remaining = max(0.0, deadline - time.monotonic())
    fallback = bounded_release_call(fallback_fn, remaining)
    attempts = [{"channel": "primary", **primary},
                {"channel": "fallback", **fallback}]
    if fallback.get("released"):
        return {"released": True, "confirmed": True, "channel": "fallback",
                "primary": primary, "fallback": fallback,
                "fallback_stalled_at_bound": False,
                "attempts": attempts, "timeout_s": bound}
    return {"released": False, "confirmed": False, "channel": "fallback",
            "primary": primary, "fallback": fallback,
            "fallback_stalled_at_bound": bool(fallback.get("stalled")),
            "attempts": attempts, "timeout_s": bound}


def bounded_two_channel_release(
        primary_fn: Callable[[], Any],
        fallback_fn: Callable[[], Any] | None,
        timeout_s: float) -> dict[str, Any]:
    """Run primary then fallback inside one shared per-host release deadline.

    A release counts only when primary or fallback confirms it. A stall or a
    refusal leaves ``released``/``confirmed`` false.
    """
    bound = max(0.0, float(timeout_s))
    deadline = time.monotonic() + bound
    return _two_channel_until(primary_fn, fallback_fn, deadline, bound)


def _channel_errors(seq: Mapping[str, Any], fallback_configured: bool) -> list[str]:
    errors: list[str] = []
    primary = seq.get("primary") or {}
    fallback = seq.get("fallback") or {}
    if seq.get("released") and seq.get("channel") == "primary":
        return errors
    if "error" in primary:
        errors.append(f"primary_release_failed: {primary['error']}")
    elif primary.get("stalled"):
        errors.append("primary_release_stalled_bounded")
    if seq.get("released") and seq.get("channel") == "fallback":
        errors.append("used_fallback_release")
        return errors
    if not fallback_configured:
        errors.append("no_fallback_release_configured")
        return errors
    if "error" in fallback:
        errors.append(f"fallback_release_failed: {fallback['error']}")
    elif fallback.get("stalled"):
        errors.append("fallback_release_stalled_bounded")
    return errors


def bounded_release_callbacks(
        primary: Callable[[str, str], Any] | None,
        fallback: Callable[[str, str], Any] | None,
        unit_id: str, reason: str, timeout_s: float) -> dict[str, Any]:
    """Bound primary+fallback callbacks inside one shared per-unit deadline."""
    primary_fn = ((lambda: primary(unit_id, reason)) if primary is not None else
                  (lambda: {"released": False,
                            "error": "no_primary_release_configured"}))
    fallback_fn = (lambda: fallback(unit_id, reason)) if fallback is not None else None
    seq = bounded_two_channel_release(primary_fn, fallback_fn, timeout_s)
    errors = _channel_errors(seq, fallback is not None)
    return {**seq, "errors": errors, "confirmed": bool(seq.get("released"))}


def bounded_release_hosts(
        hosts: Sequence[str],
        primary_by_host: Mapping[str, Callable[[], Any]],
        fallback_by_host: Mapping[str, Callable[[], Any]] | None,
        timeout_s: float) -> dict[str, dict[str, Any]]:
    """Release several hosts from one detection instant within one per-host bound.

    Every host gets the same shared deadline measured from the single detection
    instant; hosts run concurrently so a stalled first host cannot push a later
    host outside its bound.
    """
    bound = max(0.0, float(timeout_s))
    deadline = time.monotonic() + bound
    results: dict[str, dict[str, Any]] = {}
    threads: list[threading.Thread] = []

    def worker(host: str) -> None:
        primary = primary_by_host[host]
        fallback = None
        if fallback_by_host is not None and host in fallback_by_host:
            fallback = fallback_by_host[host]
        seq = _two_channel_until(primary, fallback, deadline, bound)
        results[host] = {"host": host, **seq,
                         "errors": _channel_errors(seq, fallback is not None)}

    for host in hosts:
        thread = threading.Thread(target=worker, args=(str(host),), daemon=True)
        threads.append(thread)
        thread.start()
    for thread in threads:
        remaining = max(0.0, deadline - time.monotonic())
        thread.join(remaining)
    for thread in threads:
        if thread.is_alive():
            thread.join(0.005)
    for host in hosts:
        if str(host) not in results:
            results[str(host)] = {
                "host": str(host), "released": False, "confirmed": False,
                "channel": "primary", "primary": {"released": False,
                                                  "confirmed": False,
                                                  "stalled": True, "bounded": True},
                "fallback": None, "fallback_stalled_at_bound": False,
                "errors": ["release_host_thread_unconfirmed"], "timeout_s": bound}
    return results


class DeadmanLeaseRelease:
    """Independent dead-man lease release with one confirmation rule.

    A separate timer/poller expires after ``detection_latency_s`` of silence and
    releases through a primary channel and an independent fallback inside one
    shared per-host deadline. A release is counted only when primary or fallback
    confirms it; otherwise ``released`` stays false and the poller keeps trying.
    ``before_release(unit_id, reason)`` is invoked before each release callback
    so the caller persists STOP first.
    """

    def __init__(self, unit_id: str, hosts: list[str], *,
                 primary_release: Callable[[str, str], Any],
                 fallback_release: Callable[[str, str], Any] | None = None,
                 detection_latency_s: float,
                 release_bound_s: float,
                 poll_interval_s: float,
                 total_bound_s: float = 60.0,
                 bound_includes_poll: bool = False,
                 include_poll_in_worst_case: bool = False,
                 clock: Callable[[], float] = time.monotonic,
                 schema: str = DEADMAN_SCHEMA,
                 before_release: Callable[[str, str], Any] | None = None):
        if not unit_id or not hosts:
            raise ValueError("unit_id and hosts are required")
        if not callable(primary_release):
            raise ValueError("primary_release callback is required")
        self.unit_id = str(unit_id)
        self.hosts = list(hosts)
        self.primary_release = primary_release
        self.fallback_release = fallback_release
        self.detection_latency_s = float(detection_latency_s)
        self.release_bound_s = float(release_bound_s)
        self.poll_interval_s = float(poll_interval_s)
        self.total_bound_s = float(total_bound_s)
        self.bound_includes_poll = bool(bound_includes_poll)
        self.include_poll_in_worst_case = bool(include_poll_in_worst_case)
        self.schema = str(schema)
        self.before_release = before_release
        if (self.detection_latency_s < 0 or self.poll_interval_s < 0
                or self.release_bound_s < 0 or not math.isfinite(self.detection_latency_s)
                or not math.isfinite(self.poll_interval_s)
                or not math.isfinite(self.release_bound_s)):
            raise ValueError("dead-man timings must be finite and non-negative")
        if self.bound_includes_poll:
            if self.detection_latency_s + self.release_bound_s > self.total_bound_s + 1e-9:
                raise ValueError(
                    "detection latency + release bound must fit the per-host bound")
            if self.poll_interval_s > self.release_bound_s + 1e-9:
                raise ValueError(
                    "poll interval must not exceed the release bound")
            self.effective_release_timeout_s = max(
                0.0, self.release_bound_s - self.poll_interval_s)
        else:
            if (self.detection_latency_s + self.poll_interval_s
                    + self.release_bound_s > self.total_bound_s + 1e-9):
                raise ValueError(
                    "dead-man detection + poll interval + release must fit the per-host bound")
            self.effective_release_timeout_s = max(0.0, self.release_bound_s)
        self.clock = clock
        self.armed = False
        self.released = False
        self.last_heartbeat: float | None = None
        self.events: list[dict[str, Any]] = []
        self.result: dict[str, Any] | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def _worst_case_extra_card_seconds(self) -> float:
        if self.include_poll_in_worst_case:
            per_host = (self.detection_latency_s + self.poll_interval_s
                        + self.effective_release_timeout_s)
        else:
            per_host = self.detection_latency_s + self.effective_release_timeout_s
        return len(self.hosts) * per_host

    def arm(self, now: float | None = None) -> dict[str, Any]:
        self.last_heartbeat = self.clock() if now is None else float(now)
        self.armed = True
        self.released = False
        return self.snapshot()

    def heartbeat(self, now: float | None = None) -> None:
        if self.armed and not self.released:
            self.last_heartbeat = self.clock() if now is None else float(now)

    def _wrap(self, callback: Callable[[str, str], Any],
              reason: str) -> Callable[[], Any]:
        def wrapped() -> Any:
            if self.before_release is not None:
                self.before_release(self.unit_id, reason)
            return callback(self.unit_id, reason)
        return wrapped

    def check(self, now: float | None = None) -> dict[str, Any]:
        current = self.clock() if now is None else float(now)
        if not self.armed or self.released or self.last_heartbeat is None:
            return self.snapshot()
        silence = max(0.0, current - self.last_heartbeat)
        if silence < self.detection_latency_s:
            return self.snapshot()
        reason = "independent_deadman_lease_expiry"
        deadline = time.monotonic() + self.effective_release_timeout_s
        fallback_fn = (self._wrap(self.fallback_release, reason)
                       if self.fallback_release is not None else None)
        seq = _two_channel_until(
            self._wrap(self.primary_release, reason), fallback_fn,
            deadline, self.effective_release_timeout_s)
        errors = _channel_errors(seq, self.fallback_release is not None)
        released = bool(seq.get("released"))
        self.released = released
        primary_call = seq.get("primary") or {}
        fallback_call = seq.get("fallback")
        if seq.get("channel") == "primary" and released:
            result = primary_call.get("value")
        else:
            result = ((fallback_call or {}).get("value")
                      if fallback_call is not None else primary_call.get("value"))
        self.result = {
            "schema": self.schema,
            "unit_id": self.unit_id, "hosts": list(self.hosts),
            "detected_after_s": silence,
            "detection_latency_s": self.detection_latency_s,
            "release_bound_s": self.release_bound_s,
            "poll_interval_s": self.poll_interval_s,
            "effective_release_timeout_s": self.effective_release_timeout_s,
            "per_host_release_bound_s": (
                self.detection_latency_s + self.poll_interval_s
                + self.effective_release_timeout_s),
            "worst_case_extra_card_seconds": self._worst_case_extra_card_seconds(),
            "released": released, "confirmed": released,
            "release_result": result,
            "primary_call": primary_call,
            "fallback_call": fallback_call,
            "fallback_stalled_at_bound": bool(
                seq.get("fallback_stalled_at_bound")),
            "errors": errors, "at": _now_iso(),
        }
        self.events.append(self.result)
        return self.snapshot()

    def start(self) -> None:
        """Start an independent daemon poller; safe to call more than once."""
        if self._thread is not None and self._thread.is_alive():
            return

        def loop() -> None:
            while not self._stop.is_set():
                self.check(self.clock())
                if self.released:
                    break
                self._stop.wait(self.poll_interval_s)

        self._thread = threading.Thread(target=loop, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self.armed = False
        self._stop.set()
        thread = self._thread
        if (thread is not None and thread.is_alive()
                and threading.current_thread() is not thread):
            thread.join(timeout=2.0)

    def snapshot(self) -> dict[str, Any]:
        return {
            "armed": self.armed, "released": self.released,
            "confirmed": self.released,
            "last_heartbeat": self.last_heartbeat,
            "detection_latency_s": self.detection_latency_s,
            "poll_interval_s": self.poll_interval_s,
            "release_bound_s": self.release_bound_s,
            "effective_release_timeout_s": self.effective_release_timeout_s,
            "per_host_release_bound_s": (
                self.detection_latency_s + self.poll_interval_s
                + self.effective_release_timeout_s),
            "worst_case_extra_card_seconds": self._worst_case_extra_card_seconds(),
            "events": list(self.events), "result": self.result,
        }


def admission_decision(
        *, projected_gpu_h: Any, u_max_gpu_h: float, balance_gpu_h: float,
        reserve_gpu_h: float, stopped: bool, stop_reason: str | None,
        ledger_reconciled: bool, ledger_detail: str | None,
        primary_release_present: bool, fallback_release_present: bool,
        projected_reason: str = "projected_cost_exceeds_U_max",
        insufficient_reason: str = "insufficient_balance_for_U_max_R_H",
        extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """The single stage-parameterised admission predicate.

    Projected cost must be finite and non-negative and no larger than ``U_max``.
    Admission is refused unless both release callbacks are present and the
    durable ledger is reconciled, and requires ``balance >= reserve``.
    """
    base: dict[str, Any] = dict(extra or {})
    projected = as_finite_float(projected_gpu_h)
    if projected is None or projected < 0.0:
        return {**base, "admit": False, "reason": "invalid_projected_cost",
                "balance_gpu_h": balance_gpu_h}
    if projected > float(u_max_gpu_h) + 1e-12:
        return {**base, "admit": False, "reason": projected_reason,
                "balance_gpu_h": balance_gpu_h,
                "U_max_gpu_h": float(u_max_gpu_h),
                "projected_gpu_h": projected}
    if stopped:
        return {**base, "admit": False, "reason": stop_reason,
                "balance_gpu_h": balance_gpu_h}
    if not ledger_reconciled:
        return {**base, "admit": False,
                "reason": "ledger_unreconciled_or_ambiguous",
                "detail": ledger_detail, "balance_gpu_h": balance_gpu_h}
    if not primary_release_present or not fallback_release_present:
        return {**base, "admit": False,
                "reason": "deadman_release_callbacks_missing",
                "balance_gpu_h": balance_gpu_h}
    ok = balance_gpu_h + 1e-12 >= reserve_gpu_h
    return {**base, "admit": bool(ok),
            "reason": "ok" if ok else insufficient_reason,
            "balance_gpu_h": balance_gpu_h, "required_gpu_h": reserve_gpu_h}


def reconcile_ledger_entries(
        entries: Sequence[Mapping[str, Any]] | None, *,
        allow_empty: bool = True,
        allow_charged_fallback: bool = True,
        scheduler_actual_gpu_h: float | None = None,
        error: str | None = None,
        tolerance_gpu_h: float = 1e-6) -> dict[str, Any]:
    """Reconcile cumulative S from durable attempt entries.

    Any malformed, duplicate, unknown-state, non-finite or negative entry, an
    explicit error, or disagreement with the scheduler/lease total refuses
    reconciliation rather than being counted as zero.  When
    ``allow_charged_fallback`` is false, only uncapped actual spend fields are
    accepted; charged-only entries refuse reconciliation.
    """
    reason = None
    seen: set[str] = set()
    total_card_seconds = 0.0
    rows = list(entries or [])
    if error:
        reason = f"ledger_error: {error}"
    elif not rows and not allow_empty:
        reason = "ledger_empty_or_unknown"
    for i, raw in enumerate(rows):
        if reason is not None:
            break
        if not isinstance(raw, Mapping):
            reason = f"ledger_entry_{i}_malformed"
            break
        aid = raw.get("attempt_id") or raw.get("attempt") or raw.get("unit_id")
        if not isinstance(aid, str) or not aid:
            reason = f"ledger_entry_{i}_missing_attempt_id"
            break
        if aid in seen:
            reason = f"ledger_duplicate_attempt_id:{aid}"
            break
        seen.add(aid)
        status = raw.get("status")
        if status is not None and str(status) not in TERMINAL_STATUSES:
            reason = f"ledger_entry_{i}_unknown_state:{status}"
            break
        value = None
        if raw.get("actual_card_seconds") is not None:
            value = as_finite_float(raw.get("actual_card_seconds"))
        elif raw.get("actual_gpu_h") is not None:
            v = as_finite_float(raw.get("actual_gpu_h"))
            value = None if v is None else v * 3600.0
        elif allow_charged_fallback and raw.get("charged_card_seconds") is not None:
            value = as_finite_float(raw.get("charged_card_seconds"))
        elif allow_charged_fallback and raw.get("charged_gpu_h") is not None:
            v = as_finite_float(raw.get("charged_gpu_h"))
            value = None if v is None else v * 3600.0
        if value is None or value < 0.0:
            reason = f"ledger_entry_{i}_invalid_actual_spend"
            break
        total_card_seconds += value
    total_gpu_h = total_card_seconds / 3600.0
    if reason is None and scheduler_actual_gpu_h is not None:
        sched = as_finite_float(scheduler_actual_gpu_h)
        if sched is None or sched < 0.0 or abs(sched - total_gpu_h) > tolerance_gpu_h:
            reason = "ledger_disagrees_with_scheduler_or_lease_records"
    return {
        "reconciled": reason is None,
        "reason": reason,
        "total_card_seconds": total_card_seconds,
        "reconciled_actual_gpu_h": total_gpu_h,
        "entries": rows,
        "scheduler_actual_gpu_h": scheduler_actual_gpu_h,
    }


def _start_id(value: str) -> str:
    return re.sub(r"__a\d+$", "", str(value))


def _attempt_number(attempt_id: str) -> int | None:
    match = re.search(r"__a(\d+)$", str(attempt_id))
    return int(match.group(1)) if match else None


def _entry_exposed(term: Mapping[str, Any], status: str) -> bool:
    if status in {"complete", "completed"}:
        return True
    if term.get("completed_arms"):
        return True
    if term.get("outcome") is not None:
        return True
    for key in ("scientific_outcome_assigned", "exposed", "exposure_completed"):
        if term.get(key):
            return True
    zero = term.get("zero_exposure") if isinstance(term.get("zero_exposure"), Mapping) else None
    for counter, flag in ZERO_EXPOSURE_COUNTERS:
        value = term.get(counter)
        if value is None and zero is not None:
            value = zero.get(counter)
        if value not in (None, 0, False):
            return True
        flag_value = term.get(flag)
        if flag_value is None and zero is not None:
            flag_value = zero.get(flag)
        if flag_value is False:
            return True
    return False


def scan_attempt_directories(
        roots: Sequence[str | Path | None], *,
        exclude_paths: Sequence[str | Path] = (),
        allow_empty: bool = True,
        allow_charged_fallback: bool = True,
        require_terminal_status: bool = True) -> dict[str, Any]:
    """Scan durable attempt directories and reconcile cumulative S.

    Any child directory without ``terminal.json``, or with an unreadable,
    malformed or unknown terminal state, refuses reconciliation; it is never
    skipped as zero. Duplicate attempt IDs are refused by the ledger.
    """
    excluded = {Path(p).resolve() for p in exclude_paths if p is not None}
    entries: list[dict[str, Any]] = []
    seen_paths: set[Path] = set()
    for root in roots:
        if root is None:
            continue
        base = Path(root)
        if not base.exists() or not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            try:
                child_resolved = child.resolve()
            except OSError:
                continue
            if child_resolved in excluded or child_resolved in seen_paths:
                continue
            if not child.is_dir():
                continue
            seen_paths.add(child_resolved)
            terminal_path = child / "terminal.json"
            if not terminal_path.is_file():
                return {
                    **reconcile_ledger_entries(
                        [], allow_empty=allow_empty,
                        allow_charged_fallback=allow_charged_fallback,
                        error=f"attempt_directory_without_terminal:{child.name}"),
                    "entries": [], "scan_error": "attempt_directory_without_terminal",
                    "path": str(child),
                }
            try:
                term = json.loads(terminal_path.read_text())
            except Exception as exc:
                return {
                    **reconcile_ledger_entries(
                        [], allow_empty=allow_empty,
                        allow_charged_fallback=allow_charged_fallback,
                        error=f"unreadable_terminal:{terminal_path}:{exc}"),
                    "entries": [], "scan_error": "unreadable_terminal",
                    "path": str(terminal_path),
                }
            if not isinstance(term, Mapping):
                return {
                    **reconcile_ledger_entries(
                        [], allow_empty=allow_empty,
                        allow_charged_fallback=allow_charged_fallback,
                        error=f"malformed_terminal:{terminal_path}"),
                    "entries": [], "scan_error": "malformed_terminal",
                    "path": str(terminal_path),
                }
            status = str(term.get("status") or "unknown")
            if require_terminal_status and status not in TERMINAL_STATUSES:
                return {
                    **reconcile_ledger_entries(
                        [], allow_empty=allow_empty,
                        allow_charged_fallback=allow_charged_fallback,
                        error=f"terminal_unknown_state:{terminal_path}:{status}"),
                    "entries": [], "scan_error": "terminal_unknown_state",
                    "path": str(terminal_path),
                }
            unit_id = str(term.get("unit_id") or _start_id(child.name))
            attempt_id = str(term.get("attempt_id") or child.name)
            completed_arms = list(term.get("completed_arms") or [])
            entry: dict[str, Any] = {
                "attempt_id": attempt_id, "unit_id": unit_id, "status": status,
                "completed_arms": completed_arms,
                "outcome": term.get("outcome"),
                "exposed": _entry_exposed(term, status),
                "actual_gpu_h": term.get("actual_gpu_h"),
                "charged_gpu_h": term.get("charged_gpu_h"),
                "terminal_path": str(terminal_path),
                "receipt": dict(term),
            }
            if term.get("actual_card_seconds") is not None:
                entry["actual_card_seconds"] = term.get("actual_card_seconds")
            if term.get("charged_card_seconds") is not None:
                entry["charged_card_seconds"] = term.get("charged_card_seconds")
            entries.append(entry)
    reconciled = reconcile_ledger_entries(
        entries, allow_empty=allow_empty,
        allow_charged_fallback=allow_charged_fallback)
    reconciled["entries"] = entries
    return reconciled


def _zero_exposure_evidence(term: Mapping[str, Any]) -> bool:
    """Return True only when an explicit zero-exposure admission-failure receipt exists."""
    if _entry_exposed(term, str(term.get("status") or "")):
        return False
    if term.get("completed_arms"):
        return False
    if term.get("outcome") is not None:
        return False
    if term.get("scientific_outcome_assigned"):
        return False
    receipt = term.get("admission_failure_receipt")
    marker = (term.get("receipt_kind")
              or (receipt.get("receipt_kind") if isinstance(receipt, Mapping) else None)
              or term.get("kind"))
    explicit_failure = (
        marker in {"zero_exposure_admission_failure",
                   "zero_exposure_admission_failure_receipt",
                   "admission_failure_receipt"}
        or term.get("admission_failed") is True
        or (isinstance(term.get("evidence"), Mapping)
            and term["evidence"].get("admission_failed") is True)
        or str(term.get("status")) in {"admission_failed", "admission_failure"}
        or (isinstance(receipt, Mapping) and receipt.get("admission_failed") is True)
    )
    if not explicit_failure:
        return False
    zero_sources: list[Mapping[str, Any]] = []
    if isinstance(term.get("zero_exposure"), Mapping):
        zero_sources.append(term["zero_exposure"])
    if isinstance(receipt, Mapping):
        if isinstance(receipt.get("zero_exposure"), Mapping):
            zero_sources.append(receipt["zero_exposure"])
        zero_sources.append(receipt)
    if isinstance(term.get("evidence"), Mapping):
        if isinstance(term["evidence"].get("zero_exposure"), Mapping):
            zero_sources.append(term["evidence"]["zero_exposure"])
        zero_sources.append(term["evidence"])
    zero_sources.append(term)
    for counter, flag in ZERO_EXPOSURE_COUNTERS:
        found = False
        for source in zero_sources:
            if counter in source:
                value = source.get(counter)
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    return False
                if value != 0:
                    return False
                found = True
                break
            if flag in source:
                if source.get(flag) is not True:
                    return False
                found = True
                break
        if not found:
            return False
    return True


def check_recovery_eligibility(
        unit_id: str, attempt_id: str,
        ledger_entries: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Allow only the single recovery after an explicit zero-exposure admission failure."""
    entries = list(ledger_entries or [])
    attempt_number = _attempt_number(attempt_id)
    start_id = _start_id(unit_id)
    if any(str(e.get("attempt_id")) == str(attempt_id) for e in entries):
        return {"allow": False, "reason": "attempt_id_already_consumed"}
    prior = [
        e for e in entries
        if e.get("attempt_id") != attempt_id
        and _start_id(str(e.get("unit_id") or _start_id(str(e.get("attempt_id"))))) == start_id
    ]
    if attempt_number is None or attempt_number <= 1:
        if prior:
            return {"allow": False, "reason": "first_attempt_id_reused"}
        return {"allow": True, "reason": "first_attempt"}
    if attempt_number > 2:
        return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
    if not prior:
        return {"allow": False, "reason": "recovery_without_prior_attempt_record"}
    if len(prior) > 1 or any(
            (_attempt_number(str(e.get("attempt_id") or "")) or 1) >= 2 for e in prior):
        return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
    if any(bool(e.get("exposed")) for e in prior):
        return {"allow": False, "reason": "prior_attempt_had_exposure"}
    for entry in prior:
        receipt = entry.get("receipt") if isinstance(entry.get("receipt"), Mapping) else {}
        merged = dict(entry)
        merged.update(receipt)
        if not _zero_exposure_evidence(merged):
            return {"allow": False,
                    "reason": "prior_attempt_not_zero_exposure_admission_failure_receipt"}
    return {"allow": True, "reason": "zero_exposure_admission_failure_recovery"}
