"""§4F launch-binding guards: budget, independent dead-man release and storage.

§4F equivalents adapted from the -76 revision-5 branch guards
(``compute-20261219-76-d3c-budget`` @ ``fb31ff281``; ``d3c_budget.py`` sha256
``e7430c00d12dc700db5522d80180b8972771384ca5f79c4c412c0471828d0a5d``), with the
§4F constants from the published stage record ``reports/20261219-4f-stage-record``
(``budget.json`` and ``storage_projection.json``):

* cap 260 GPU-h; per-admission-unit interruption cap U_max = 1.0 GPU-h;
* one held A100 card; detection latency 5 s, release after detection <= 55 s;
* H = 60/3600 = 0.016666666666666666 GPU-h; R = 1.0 GPU-h;
* admission reserve U_max + R + H = 2.0166666666666666 GPU-h;
* storage: 853,754 B / 127 entries per campaign, 19,221,276 B / 11,972 entries
  per 2,240 audit fits, retained partial audits for up to two attempts per unit;
  base admission free bytes/entries 13,764,142,232 / 1,694,226; pre-attempt
  check requires retained_so_far + attempt worst case 3,844,063 B / 776 entries
  + 5 GiB bytes margin.

Pure Python/standard library; no launch, lease, GPU or data read.  The guards
accept injectable clocks, release hooks and state paths for synthetic tests.
"""
from __future__ import annotations

import json
import math
import re
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

# ---- §4F constants (published stage record budget.json / storage_projection.json) ----
CAP_GPU_H = 260.0
U_MAX_GPU_H = 1.0
R_GPU_H = 1.0
DETECTION_LATENCY_S = 5.0
MAX_POLL_INTERVAL_S = 1.0
RELEASE_AFTER_DETECTION_BOUND_SECONDS = 55.0
RELEASE_BOUND_SECONDS = DETECTION_LATENCY_S + RELEASE_AFTER_DETECTION_BOUND_SECONDS
# Within the 55 s post-detection bound, at most one poll interval can be
# consumed before the release callback is entered.
RELEASE_CALL_BOUND_SECONDS = RELEASE_AFTER_DETECTION_BOUND_SECONDS - MAX_POLL_INTERVAL_S
HELD_CARDS = 1
H_GPU_H = HELD_CARDS * RELEASE_BOUND_SECONDS / 3600.0
ADMIT_RESERVE_GPU_H = U_MAX_GPU_H + R_GPU_H + H_GPU_H
UNIT_DEADLINE_CARD_SECONDS = U_MAX_GPU_H * 3600.0
RELEASE_RESERVE_CARD_SECONDS = H_GPU_H * 3600.0
TELEMETRY_MAX_GAP_S = 30.0
FUTURE_SKEW_TOLERANCE_S = 2.0

MIB = 1024 * 1024
GIB = 1024 * 1024 * 1024
PER_CAMPAIGN_BYTES = 853754
PER_CAMPAIGN_ENTRIES = 127
AUDIT_FITS_TOTAL = 18200
AUDIT_RATE_BYTES = 19221276
AUDIT_RATE_ENTRIES = 11972
AUDIT_RATE_FITS = 2240
CAMPAIGNS_TOTAL = 1456
RETAINED_UNITS_MAX = 364
RETAINED_FAILED_ATTEMPTS_PER_UNIT = 2
HOST_MARGIN_BYTES = 5 * GIB

BASE_BYTES = CAMPAIGNS_TOTAL * PER_CAMPAIGN_BYTES + math.ceil(
    AUDIT_FITS_TOTAL * AUDIT_RATE_BYTES / AUDIT_RATE_FITS)
BASE_ENTRIES = CAMPAIGNS_TOTAL * PER_CAMPAIGN_ENTRIES + math.ceil(
    AUDIT_FITS_TOTAL * AUDIT_RATE_ENTRIES / AUDIT_RATE_FITS)
ATTEMPT_WORST_CASE_BYTES = 4 * PER_CAMPAIGN_BYTES + math.ceil(
    50 * AUDIT_RATE_BYTES / AUDIT_RATE_FITS)
ATTEMPT_WORST_CASE_ENTRIES = 4 * PER_CAMPAIGN_ENTRIES + math.ceil(
    50 * AUDIT_RATE_ENTRIES / AUDIT_RATE_FITS)
RETAINED_BYTES_MAX = RETAINED_UNITS_MAX * RETAINED_FAILED_ATTEMPTS_PER_UNIT * ATTEMPT_WORST_CASE_BYTES
RETAINED_ENTRIES_MAX = RETAINED_UNITS_MAX * RETAINED_FAILED_ATTEMPTS_PER_UNIT * ATTEMPT_WORST_CASE_ENTRIES
TOTAL_OUTPUT_TREE_BYTES = BASE_BYTES + RETAINED_BYTES_MAX
TOTAL_OUTPUT_TREE_ENTRIES = BASE_ENTRIES + RETAINED_ENTRIES_MAX
HOST_REQUIRED_EACH_BYTES = 2 * TOTAL_OUTPUT_TREE_BYTES + HOST_MARGIN_BYTES
HOST_REQUIRED_EACH_ENTRIES = 2 * TOTAL_OUTPUT_TREE_ENTRIES

BUDGET_SCHEMA = "b4f_budget_guard/v1"
STORAGE_SCHEMA = "b4f_storage_guard/v1"
DEADMAN_SCHEMA = "b4f_independent_deadman_release/v1"


class B4FBudgetStop(RuntimeError):
    """A safe budget STOP: no further unit may be admitted."""


class B4FStorageStop(RuntimeError):
    """A safe storage STOP: the attempt is refused before any start."""


def utc(epoch: float) -> str:
    return datetime.fromtimestamp(float(epoch), tz=timezone.utc).isoformat(timespec="seconds")


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat(timespec="seconds")


def _as_finite_float(value: Any) -> float | None:
    try:
        x = float(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return x if math.isfinite(x) else None


def _atomic_json(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)


def _bounded_release_call(fn: Callable[[], Any], timeout_s: float) -> dict[str, Any]:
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
        return {"released": False, "stalled": True, "bounded": True,
                "elapsed_s": elapsed, "timeout_s": float(timeout_s)}
    if "error" in result:
        return {"released": False, "stalled": False, "bounded": True,
                "elapsed_s": elapsed, "error": result["error"]}
    value = result.get("value")
    released = not (isinstance(value, Mapping) and value.get("released") is False)
    return {"released": bool(released), "stalled": False, "bounded": True,
            "elapsed_s": elapsed, "value": value}


def _bounded_two_channel_release(
        primary_fn: Callable[[], Any],
        fallback_fn: Callable[[], Any] | None,
        timeout_s: float) -> dict[str, Any]:
    """Run primary then fallback inside one shared release deadline."""
    bound = max(0.0, float(timeout_s))
    deadline = time.monotonic() + bound
    primary_budget = bound / 2.0 if fallback_fn is not None else bound
    primary = _bounded_release_call(
        primary_fn, min(primary_budget, max(0.0, deadline - time.monotonic())))
    if primary.get("released"):
        return {"released": True, "channel": "primary", "primary": primary,
                "fallback": None, "attempts": [{"channel": "primary", **primary}]}
    if fallback_fn is None:
        return {"released": False, "channel": "primary", "primary": primary,
                "fallback": None, "attempts": [{"channel": "primary", **primary}]}
    remaining = max(0.0, deadline - time.monotonic())
    fallback = _bounded_release_call(fallback_fn, remaining)
    attempts = [{"channel": "primary", **primary}, {"channel": "fallback", **fallback}]
    return {"released": bool(fallback.get("released")),
            "channel": "fallback", "primary": primary, "fallback": fallback,
            "attempts": attempts}


def bounded_release_callbacks(
        primary: Callable[[str, str], Any] | None,
        fallback: Callable[[str, str], Any] | None,
        unit_id: str, reason: str,
        timeout_s: float = RELEASE_CALL_BOUND_SECONDS) -> dict[str, Any]:
    """Bound primary+fallback callbacks inside one shared per-unit deadline."""
    primary_fn = ((lambda: primary(unit_id, reason)) if primary is not None else
                  (lambda: {"released": False, "error": "no_primary_release_configured"}))
    fallback_fn = (lambda: fallback(unit_id, reason)) if fallback is not None else None
    seq = _bounded_two_channel_release(primary_fn, fallback_fn, timeout_s)
    errors: list[str] = []
    if not seq.get("released"):
        primary_call = seq.get("primary") or {}
        if "error" in primary_call:
            errors.append(f"primary_release_failed: {primary_call['error']}")
        elif primary_call.get("stalled"):
            errors.append("primary_release_stalled_bounded")
        if fallback is None:
            errors.append("no_fallback_release_configured")
        else:
            fallback_call = seq.get("fallback") or {}
            if "error" in fallback_call:
                errors.append(f"fallback_release_failed: {fallback_call['error']}")
            elif fallback_call.get("stalled"):
                errors.append("fallback_release_stalled_bounded")
    elif seq.get("channel") == "fallback":
        errors.append("used_fallback_release")
    return {**seq, "errors": errors}


class DeadmanLeaseRelease:
    """Independent dead-man lease release (single card / exact HTCondor job).

    Adapted unchanged in semantics from the -76 revision-5 ``DeadmanLeaseRelease``:
    a separate timer/poller expires after ``detection_latency_s`` of watchdog
    silence and releases through a primary channel and an independent fallback
    (e.g. submit-host ``condor_rm`` on the exact job ID and schedd hold), so a
    stalled guard/watchdog cannot leave the card held.
    """

    def __init__(self, unit_id: str, hosts: list[str], *, primary_release: Callable[[str, str], Any],
                 fallback_release: Callable[[str, str], Any] | None = None,
                 detection_latency_s: float = DETECTION_LATENCY_S,
                 release_bound_s: float = RELEASE_AFTER_DETECTION_BOUND_SECONDS,
                 poll_interval_s: float = 1.0, clock: Callable[[], float] = time.monotonic):
        if not unit_id or not hosts:
            raise ValueError("unit_id and hosts are required")
        self.unit_id = str(unit_id)
        self.hosts = list(hosts)
        self.primary_release = primary_release
        self.fallback_release = fallback_release
        self.detection_latency_s = float(detection_latency_s)
        self.release_bound_s = float(release_bound_s)
        self.poll_interval_s = float(poll_interval_s)
        if self.detection_latency_s < 0 or self.poll_interval_s < 0 or self.release_bound_s < 0:
            raise ValueError("dead-man timings must be non-negative")
        if self.poll_interval_s > self.release_bound_s + 1e-9:
            raise ValueError("poll interval must fit inside the release bound")
        if self.detection_latency_s + self.release_bound_s > 60.0 + 1e-9:
            raise ValueError("detection latency + release bound must fit the 60 s per-host reserve")
        self.clock = clock
        self.armed = False
        self.released = False
        self.last_heartbeat: float | None = None
        self.events: list[dict[str, Any]] = []
        self.result: dict[str, Any] | None = None
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def arm(self, now: float | None = None) -> dict[str, Any]:
        self.last_heartbeat = self.clock() if now is None else float(now)
        self.armed = True
        self.released = False
        return self.snapshot()

    def heartbeat(self, now: float | None = None) -> None:
        if self.armed and not self.released:
            self.last_heartbeat = self.clock() if now is None else float(now)

    def check(self, now: float | None = None) -> dict[str, Any]:
        current = self.clock() if now is None else float(now)
        if not self.armed or self.released or self.last_heartbeat is None:
            return self.snapshot()
        silence = max(0.0, current - self.last_heartbeat)
        if silence < self.detection_latency_s:
            return self.snapshot()
        errors: list[str] = []
        result: Any = None
        effective_release_timeout = max(0.0, self.release_bound_s - self.poll_interval_s)
        seq = _bounded_two_channel_release(
            lambda: self.primary_release(self.unit_id, "independent_deadman_lease_expiry"),
            (lambda: self.fallback_release(self.unit_id, "independent_deadman_lease_expiry"))
            if self.fallback_release is not None else None,
            effective_release_timeout)
        primary_call = seq.get("primary") or {}
        fallback_call = seq.get("fallback")
        if seq.get("released") and seq.get("channel") == "primary":
            result = primary_call.get("value")
        elif seq.get("released") and seq.get("channel") == "fallback":
            errors.append("used_fallback_release")
            result = (fallback_call or {}).get("value")
        else:
            if "error" in primary_call:
                errors.append(f"primary_release_failed: {primary_call['error']}")
            elif primary_call.get("stalled"):
                errors.append("primary_release_stalled_bounded")
            if self.fallback_release is None:
                errors.append("no_fallback_release_configured")
            elif fallback_call is not None:
                if "error" in fallback_call:
                    errors.append(f"fallback_release_failed: {fallback_call['error']}")
                elif fallback_call.get("stalled"):
                    errors.append("fallback_release_stalled_bounded")
            result = (fallback_call or {}).get("value", primary_call.get("value"))
        self.released = bool(seq.get("released"))
        self.result = {
            "schema": DEADMAN_SCHEMA,
            "unit_id": self.unit_id, "hosts": list(self.hosts),
            "detected_after_s": silence, "detection_latency_s": self.detection_latency_s,
            "release_bound_s": self.release_bound_s,
            "poll_interval_s": self.poll_interval_s,
            "effective_release_timeout_s": effective_release_timeout,
            "worst_case_extra_card_seconds": len(self.hosts) * (
                self.detection_latency_s + effective_release_timeout),
            "released": self.released, "release_result": result,
            "primary_call": primary_call, "fallback_call": fallback_call,
            "errors": errors, "at": _now_iso(),
        }
        self.events.append(self.result)
        return self.snapshot()

    def start(self) -> None:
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

    def snapshot(self) -> dict[str, Any]:
        return {
            "armed": self.armed, "released": self.released,
            "last_heartbeat": self.last_heartbeat,
            "detection_latency_s": self.detection_latency_s,
            "release_bound_s": self.release_bound_s,
            "poll_interval_s": self.poll_interval_s,
            "effective_release_timeout_s": max(0.0, self.release_bound_s - self.poll_interval_s),
            "worst_case_extra_card_seconds": len(self.hosts) * (
                self.detection_latency_s + max(0.0, self.release_bound_s - self.poll_interval_s)),
            "events": list(self.events), "result": self.result,
        }


class B4FStorageGuard:
    """§4F storage projection and pre-attempt free bytes/entries check."""

    def __init__(self, state_path: str | Path | None = None):
        self.state_path = Path(state_path) if state_path else None
        self.state: dict[str, Any] = {
            "schema": STORAGE_SCHEMA, "events": [], "stopped": False, "stop_reason": None,
            "projection": self.projection(),
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != STORAGE_SCHEMA:
                raise ValueError("storage state schema differs")
            self.state = loaded

    @staticmethod
    def projection() -> dict[str, Any]:
        return {
            "per_campaign_bytes": PER_CAMPAIGN_BYTES,
            "per_campaign_entries": PER_CAMPAIGN_ENTRIES,
            "audit_rate_bytes": AUDIT_RATE_BYTES,
            "audit_rate_entries": AUDIT_RATE_ENTRIES,
            "audit_rate_fits": AUDIT_RATE_FITS,
            "campaigns_total": CAMPAIGNS_TOTAL,
            "audit_fits_total": AUDIT_FITS_TOTAL,
            "base_bytes": BASE_BYTES,
            "base_entries": BASE_ENTRIES,
            "retained_failed_attempts_per_unit_max": RETAINED_FAILED_ATTEMPTS_PER_UNIT,
            "retained_units_max": RETAINED_UNITS_MAX,
            "attempt_worst_case_bytes": ATTEMPT_WORST_CASE_BYTES,
            "attempt_worst_case_entries": ATTEMPT_WORST_CASE_ENTRIES,
            "retained_bytes_max": RETAINED_BYTES_MAX,
            "retained_entries_max": RETAINED_ENTRIES_MAX,
            "total_output_tree_bytes": TOTAL_OUTPUT_TREE_BYTES,
            "total_output_tree_entries": TOTAL_OUTPUT_TREE_ENTRIES,
            "host_margin_bytes": HOST_MARGIN_BYTES,
            "host_required_each_bytes": HOST_REQUIRED_EACH_BYTES,
            "host_required_each_entries": HOST_REQUIRED_EACH_ENTRIES,
            "host_rule": "free_bytes >= 2*(base+retained)+5 GiB and free_entries >= 2*(base+retained entries) at base admission",
            "further_attempt_rule": "before each attempt refuse unless free_bytes >= retained_bytes + attempt_worst_case_bytes + 5 GiB and free_entries >= retained_entries + attempt_worst_case_entries",
        }

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def base_admission_check(self, unit_id: str, host_free_bytes: Mapping[str, int],
                             host_free_entries: Mapping[str, int] | None = None) -> dict[str, Any]:
        bytes_ok = bool(host_free_bytes) and all(
            int(v) >= HOST_REQUIRED_EACH_BYTES for v in host_free_bytes.values())
        entries_ok = bool(host_free_entries) and all(
            int(v) >= HOST_REQUIRED_EACH_ENTRIES for v in host_free_entries.values())
        allow = bool(bytes_ok and entries_ok)
        event = {
            "at": _now_iso(), "event": "base_admission_space_check", "unit_id": unit_id,
            "host_free_bytes": {str(k): int(v) for k, v in (host_free_bytes or {}).items()},
            "host_free_entries": {str(k): int(v) for k, v in (host_free_entries or {}).items()},
            "required_free_bytes": HOST_REQUIRED_EACH_BYTES,
            "required_free_entries": HOST_REQUIRED_EACH_ENTRIES, "allow": allow,
        }
        self.state["events"].append(event)
        if not allow:
            self.state["stopped"] = True
            self.state["stop_reason"] = "storage_stop_base_admission_space"
        self._save()
        return {"allow": allow, "required_free_bytes": HOST_REQUIRED_EACH_BYTES,
                "required_free_entries": HOST_REQUIRED_EACH_ENTRIES, "event": event}

    def pre_attempt_check(self, attempt_id: str, *, host: str, free_bytes: int, free_entries: int,
                          retained_bytes: int, retained_entries: int,
                          further_attempt: bool = True,
                          copy_host: str | None = None,
                          copy_free_bytes: int | None = None,
                          copy_free_entries: int | None = None) -> dict[str, Any]:
        retained_b = max(0, int(retained_bytes))
        retained_e = max(0, int(retained_entries))
        free_b = int(free_bytes)
        free_e = int(free_entries)
        required_b = retained_b + ATTEMPT_WORST_CASE_BYTES + HOST_MARGIN_BYTES
        required_e = retained_e + ATTEMPT_WORST_CASE_ENTRIES
        primary_ok = bool(free_b >= required_b and free_e >= required_e)
        if copy_host is None or copy_free_bytes is None or copy_free_entries is None:
            copy_ok = False
        else:
            copy_ok = bool(int(copy_free_bytes) >= required_b
                           and int(copy_free_entries) >= required_e)
        allow = bool(primary_ok and copy_ok)
        event = {
            "at": _now_iso(), "event": "pre_attempt_space_check", "attempt_id": str(attempt_id),
            "host": str(host), "further_attempt": bool(further_attempt),
            "free_bytes": free_b, "free_entries": free_e,
            "retained_bytes": retained_b, "retained_entries": retained_e,
            "attempt_worst_case_bytes": ATTEMPT_WORST_CASE_BYTES,
            "attempt_worst_case_entries": ATTEMPT_WORST_CASE_ENTRIES,
            "host_margin_bytes": HOST_MARGIN_BYTES,
            "required_free_bytes": required_b, "required_free_entries": required_e,
            "copy_host": str(copy_host) if copy_host is not None else None,
            "copy_free_bytes": int(copy_free_bytes) if copy_free_bytes is not None else None,
            "copy_free_entries": int(copy_free_entries) if copy_free_entries is not None else None,
            "copy_required_free_bytes": required_b if copy_host is not None else None,
            "copy_required_free_entries": required_e if copy_host is not None else None,
            "copy_allow": copy_ok,
            "allow": allow,
        }
        self.state["events"].append(event)
        if not allow:
            self.state["stopped"] = True
            self.state["stop_reason"] = "storage_stop_pre_attempt_space"
        self._save()
        return {"allow": allow, "required_free_bytes": required_b,
                "required_free_entries": required_e, "copy_allow": copy_ok, "event": event}

    def snapshot(self) -> dict[str, Any]:
        return {"projection": self.projection(), "stopped": self.state["stopped"],
                "stop_reason": self.state["stop_reason"], "events": list(self.state["events"])}


class B4FBudgetGuard:
    """§4F hard 260 GPU-h admission guard and held-card-second watchdog."""

    def __init__(self, state_path: str | Path | None = None, *, cap_gpu_h: float = CAP_GPU_H,
                 deadman_primary_release: Callable[[str, str], Any] | None = None,
                 deadman_fallback_release: Callable[[str, str], Any] | None = None,
                 clock: Callable[[], float] | None = None,
                 deadman_poll_interval_s: float = 1.0):
        self.state_path = Path(state_path) if state_path else None
        self.cap_gpu_h = float(cap_gpu_h)
        self.deadman_primary_release = deadman_primary_release
        self.deadman_fallback_release = deadman_fallback_release
        self.clock = clock or time.monotonic
        self.deadman_poll_interval_s = float(deadman_poll_interval_s)
        self.deadman: DeadmanLeaseRelease | None = None
        self.state: dict[str, Any] = {
            "schema": BUDGET_SCHEMA,
            "cap_gpu_h": self.cap_gpu_h,
            "spent_card_seconds": 0.0,
            "actual_spent_card_seconds": 0.0,
            "reconciled_actual_card_seconds": 0.0,
            "ledger_reconciled": True,
            "ledger_reconciliation": None,
            "uncertain_card_seconds": 0.0,
            "outstanding_reserved_gpu_h": 0.0,
            "stopped": False,
            "stop_reason": None,
            "active": None,
            "units": [],
            "ledger_entries": [],
            "events": [],
            "constants": {
                "U_max_gpu_h": U_MAX_GPU_H,
                "R_gpu_h": R_GPU_H,
                "H_gpu_h": H_GPU_H,
                "admit_reserve_gpu_h": ADMIT_RESERVE_GPU_H,
                "unit_deadline_card_seconds": UNIT_DEADLINE_CARD_SECONDS,
                "release_reserve_card_seconds": RELEASE_RESERVE_CARD_SECONDS,
                "release_bound_seconds": RELEASE_BOUND_SECONDS,
                "detection_latency_s": DETECTION_LATENCY_S,
                "max_poll_interval_s": MAX_POLL_INTERVAL_S,
                "held_cards": HELD_CARDS,
            },
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != BUDGET_SCHEMA:
                raise ValueError("budget state schema differs")
            loaded.setdefault("reconciled_actual_card_seconds", 0.0)
            loaded.setdefault("ledger_reconciled", True)
            loaded.setdefault("ledger_reconciliation", None)
            loaded.setdefault("ledger_entries", [])
            self.state = loaded

    @property
    def spent_gpu_h(self) -> float:
        return self.state["spent_card_seconds"] / 3600.0

    @property
    def actual_spent_gpu_h(self) -> float:
        return float(self.state.get("actual_spent_card_seconds", 0.0)) / 3600.0

    @property
    def accounting_spend_gpu_h(self) -> float:
        """S = cumulative uncapped actual spend across all attempt directories."""
        reconciled = float(self.state.get("reconciled_actual_card_seconds", 0.0)) / 3600.0
        return max(self.spent_gpu_h, self.actual_spent_gpu_h, reconciled)

    @property
    def admission_balance_gpu_h(self) -> float:
        """B = 260 - S - Q with S the cumulative actual uncapped spend."""
        return self.cap_gpu_h - self.accounting_spend_gpu_h - float(
            self.state["outstanding_reserved_gpu_h"])

    @property
    def balance_gpu_h(self) -> float:
        return self.cap_gpu_h - self.spent_gpu_h - float(self.state["outstanding_reserved_gpu_h"])

    def _event(self, kind: str, **fields: Any) -> None:
        self.state["events"].append({"at": _now_iso(), "event": kind, **fields})
        self._save()

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    @staticmethod
    def _start_id(unit_or_attempt_id: str) -> str:
        return re.sub(r"__a\d+$", "", str(unit_or_attempt_id))

    @staticmethod
    def _attempt_number(attempt_id: str) -> int | None:
        match = re.search(r"__a(\d+)$", str(attempt_id))
        return int(match.group(1)) if match else None

    def reconcile_ledger(self, attempt_entries: list[Mapping[str, Any]] | tuple[Mapping[str, Any], ...],
                         *, scheduler_actual_gpu_h: float | None = None,
                         error: str | None = None,
                         tolerance_gpu_h: float = 1e-6) -> dict[str, Any]:
        """Reconcile cumulative S from all attempt directories.

        Empty entries mean no prior attempt was found: S = 0 is reconciled.
        Any malformed/duplicate/negative entry or explicit error refuses admission.
        """
        reason = None
        seen: set[str] = set()
        total_card_seconds = 0.0
        entries = list(attempt_entries or [])
        if error:
            reason = f"ledger_error: {error}"
        for i, raw in enumerate(entries):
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
            value = None
            if raw.get("actual_card_seconds") is not None:
                value = _as_finite_float(raw.get("actual_card_seconds"))
            elif raw.get("actual_gpu_h") is not None:
                v = _as_finite_float(raw.get("actual_gpu_h"))
                value = None if v is None else v * 3600.0
            elif raw.get("charged_card_seconds") is not None:
                value = _as_finite_float(raw.get("charged_card_seconds"))
            elif raw.get("charged_gpu_h") is not None:
                v = _as_finite_float(raw.get("charged_gpu_h"))
                value = None if v is None else v * 3600.0
            if value is None or value < 0.0:
                reason = f"ledger_entry_{i}_invalid_actual_spend"
                break
            total_card_seconds += value
        total_gpu_h = total_card_seconds / 3600.0
        if reason is None and scheduler_actual_gpu_h is not None:
            sched = _as_finite_float(scheduler_actual_gpu_h)
            if sched is None or sched < 0.0 or abs(sched - total_gpu_h) > tolerance_gpu_h:
                reason = "ledger_disagrees_with_scheduler_or_lease_records"
        if reason is not None:
            self.state["ledger_reconciled"] = False
            self.state["ledger_reconciliation"] = {
                "at": _now_iso(), "reconciled": False, "reason": reason,
                "attempts": len(entries), "reconciled_actual_gpu_h": total_gpu_h}
            self._event("ledger_unreconciled", reason=reason, attempts=len(entries),
                        reconciled_actual_gpu_h=total_gpu_h)
            return {"reconciled": False, "reason": reason,
                    "reconciled_actual_gpu_h": total_gpu_h}
        self.state["ledger_reconciled"] = True
        self.state["reconciled_actual_card_seconds"] = total_card_seconds
        self.state["ledger_entries"] = [dict(e) for e in entries]
        self.state["ledger_reconciliation"] = {
            "at": _now_iso(), "reconciled": True, "attempts": len(entries),
            "reconciled_actual_gpu_h": total_gpu_h}
        self._event("ledger_reconciled", attempts=len(entries),
                    reconciled_actual_gpu_h=total_gpu_h,
                    S_gpu_h=self.accounting_spend_gpu_h,
                    B_gpu_h=self.admission_balance_gpu_h)
        return {"reconciled": True, "attempts": len(entries),
                "reconciled_actual_gpu_h": total_gpu_h}

    def reconcile_attempt_directories(self, roots: list[str | Path] | tuple[str | Path, ...],
                                      *, exclude_paths: tuple[str | Path, ...] = ()) -> dict[str, Any]:
        """Scan durable attempt directories for terminal records and reconcile S."""
        excluded = {Path(p).resolve() for p in exclude_paths}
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
                terminal_path = child / "terminal.json"
                if not terminal_path.is_file():
                    continue
                seen_paths.add(child_resolved)
                try:
                    term = json.loads(terminal_path.read_text())
                except Exception as exc:
                    return self.reconcile_ledger([], error=f"unreadable_terminal:{terminal_path}:{exc}")
                if not isinstance(term, Mapping):
                    return self.reconcile_ledger([], error=f"malformed_terminal:{terminal_path}")
                unit_id = str(term.get("unit_id") or self._start_id(child.name))
                attempt_id = str(term.get("attempt_id") or child.name)
                completed_arms = list(term.get("completed_arms") or [])
                outcome = term.get("outcome")
                status = str(term.get("status") or "unknown")
                exposed = bool(
                    completed_arms or outcome is not None or
                    term.get("scientific_outcome_assigned") or term.get("exposed") or
                    term.get("exposure_completed") or status == "complete")
                entry = {
                    "attempt_id": attempt_id, "unit_id": unit_id, "status": status,
                    "exposed": exposed, "completed_arms": completed_arms,
                    "actual_gpu_h": term.get("actual_gpu_h"),
                    "charged_gpu_h": term.get("charged_gpu_h"),
                    "terminal_path": str(terminal_path),
                }
                if term.get("actual_card_seconds") is not None:
                    entry["actual_card_seconds"] = term.get("actual_card_seconds")
                elif term.get("actual_gpu_h") is not None:
                    pass
                entries.append(entry)
        return self.reconcile_ledger(entries)

    def check_recovery_eligibility(self, unit_id: str, attempt_id: str,
                                   ledger_entries: list[Mapping[str, Any]]) -> dict[str, Any]:
        """Refuse a second attempt unless it is the single zero-exposure recovery."""
        attempt_number = self._attempt_number(attempt_id)
        start_id = self._start_id(unit_id)
        prior = [e for e in ledger_entries
                 if e.get("attempt_id") != attempt_id and
                 self._start_id(str(e.get("unit_id") or self._start_id(str(e.get("attempt_id"))))) == start_id]
        if any(str(e.get("attempt_id")) == str(attempt_id) for e in ledger_entries):
            return {"allow": False, "reason": "attempt_id_already_consumed"}
        if attempt_number is not None and attempt_number <= 1:
            return {"allow": True, "reason": "first_attempt"}
        if not prior:
            return {"allow": False, "reason": "recovery_without_prior_attempt_record"}
        if len(prior) >= 2:
            return {"allow": False, "reason": "single_recovery_allowance_exhausted"}
        if any(bool(e.get("exposed")) for e in prior):
            return {"allow": False, "reason": "prior_attempt_had_exposure"}
        allowed_statuses = {"interrupted", "stopped", "failed", "admission_failed", "budget_stop",
                            "infrastructure_failure"}
        if any(str(e.get("status")) not in allowed_statuses for e in prior):
            return {"allow": False, "reason": "prior_attempt_not_an_eligible_failure"}
        return {"allow": True, "reason": "zero_exposure_admission_failure_recovery"}

    def persist_stop_before_release(self, unit_id: str, reason: str, *,
                                    stop_reason: str | None = None,
                                    extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Persist the STOP durably before any release callback is invoked."""
        self.state["stopped"] = True
        self.state["stop_reason"] = stop_reason or ("budget_stop_" + str(reason))
        active = self.state.get("active")
        if active is not None and str(active.get("unit_id")) == str(unit_id):
            active["deadline_triggered"] = True
            active["stop_hook_called"] = True
            evidence = dict(active.get("evidence") or {})
            evidence.setdefault("interrupted", True)
            evidence.setdefault("scientific_outcome_assigned", False)
            evidence["stop_before_release_reason"] = str(reason)
            if extra:
                evidence.update(dict(extra))
            active["evidence"] = evidence
        self._event("budget_stop", unit_id=unit_id, reason=str(reason),
                    stop_reason=self.state["stop_reason"],
                    stop_persisted_before_release=True,
                    scientific_outcome_assigned=False)
        return {"stopped": True, "stop_reason": self.state["stop_reason"],
                "persisted_before_release": True}

    def require_admissible(self, unit_id: str, projected_gpu_h: float = U_MAX_GPU_H) -> dict[str, Any]:
        decision = self.can_admit(projected_gpu_h)
        if not decision["admit"]:
            if not self.state["stopped"] and decision["reason"] == "insufficient_balance_for_U_max_R_H":
                self.state["stopped"] = True
                self.state["stop_reason"] = "budget_stop_before_admission"
                self._event("budget_stop_before_admission",
                            balance_gpu_h=self.admission_balance_gpu_h,
                            required_gpu_h=ADMIT_RESERVE_GPU_H, candidate_unit=unit_id)
            raise B4FBudgetStop(f"cannot admit {unit_id}: {decision['reason']}")
        return decision

    def can_admit(self, projected_gpu_h: float = U_MAX_GPU_H) -> dict[str, Any]:
        projected = _as_finite_float(projected_gpu_h)
        if projected is None or projected < 0.0:
            return {"admit": False, "reason": "invalid_projected_cost",
                    "balance_gpu_h": self.admission_balance_gpu_h}
        if projected > U_MAX_GPU_H + 1e-12:
            return {"admit": False, "reason": "projected_cost_exceeds_U_max",
                    "balance_gpu_h": self.admission_balance_gpu_h}
        if self.deadman_primary_release is None or self.deadman_fallback_release is None:
            return {"admit": False, "reason": "deadman_release_callbacks_missing",
                    "balance_gpu_h": self.admission_balance_gpu_h}
        if self.state["stopped"]:
            return {"admit": False, "reason": self.state["stop_reason"],
                    "balance_gpu_h": self.admission_balance_gpu_h}
        if not self.state.get("ledger_reconciled", True):
            detail = (self.state.get("ledger_reconciliation") or {}).get("reason")
            return {"admit": False, "reason": "ledger_unreconciled_or_ambiguous",
                    "detail": detail, "balance_gpu_h": self.admission_balance_gpu_h}
        balance = self.admission_balance_gpu_h
        ok = balance + 1e-12 >= ADMIT_RESERVE_GPU_H
        return {"admit": bool(ok), "reason": "ok" if ok else "insufficient_balance_for_U_max_R_H",
                "balance_gpu_h": balance, "required_gpu_h": ADMIT_RESERVE_GPU_H,
                "S_gpu_h": self.accounting_spend_gpu_h,
                "Q_gpu_h": float(self.state["outstanding_reserved_gpu_h"])}

    def admit(self, unit_id: str, held_cards: list[str], now: float, *,
              projected_gpu_h: float = U_MAX_GPU_H,
              evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        decision = self.require_admissible(unit_id, projected_gpu_h)
        if self.state["active"] is not None:
            raise B4FBudgetStop("another unit is active")
        if not unit_id or not held_cards:
            raise ValueError("unit_id and held_cards are required")
        if len(held_cards) != HELD_CARDS:
            raise ValueError(f"§4F binds exactly {HELD_CARDS} held card per unit, got {len(held_cards)}")
        active = {
            "unit_id": str(unit_id), "held_cards": list(held_cards), "started_at": float(now),
            "acquired_at": float(now),
            "last_telemetry_at": None, "observed_card_seconds": 0.0, "uncertain": False,
            "evidence": dict(evidence or {}), "deadline_triggered": False, "stop_hook_called": False,
        }
        self.state["active"] = active
        self.state["outstanding_reserved_gpu_h"] = U_MAX_GPU_H
        now_float = float(now)
        clock_offset = self.clock() - now_float

        def deadman_clock(offset: float = clock_offset) -> float:
            return self.clock() - offset

        def wrapped_primary(uid: str, reason: str) -> Any:
            self.persist_stop_before_release(
                uid, reason, stop_reason="budget_stop_independent_deadman_release")
            return self.deadman_primary_release(uid, reason)

        def wrapped_fallback(uid: str, reason: str) -> Any:
            self.persist_stop_before_release(
                uid, reason, stop_reason="budget_stop_independent_deadman_release")
            return self.deadman_fallback_release(uid, reason)

        self.deadman = DeadmanLeaseRelease(
            unit_id, list(held_cards), primary_release=wrapped_primary,
            fallback_release=wrapped_fallback,
            poll_interval_s=self.deadman_poll_interval_s, clock=deadman_clock)
        self.deadman.arm(now_float)
        # Arm alone does not release a stalled unit: the independent poller must run.
        self.deadman.start()
        self._event("admitted", unit_id=unit_id,
                    balance_before_gpu_h=decision["balance_gpu_h"],
                    reserved_gpu_h=U_MAX_GPU_H, held_cards=list(held_cards),
                    acquired_at=now_float, deadman_started=True)
        return dict(active)

    def observe(self, now: float, *, observed_card_seconds: float | None = None,
                last_telemetry_at: float | None = None) -> dict[str, Any]:
        active = self.state["active"]
        if active is None:
            raise ValueError("no active unit")
        if last_telemetry_at is not None:
            val = _as_finite_float(last_telemetry_at)
            if val is None or val < 0.0:
                active["telemetry_invalid"] = True
                active["uncertain"] = True
            else:
                now_val = _as_finite_float(now)
                if now_val is not None and val > now_val:
                    if val - now_val > FUTURE_SKEW_TOLERANCE_S:
                        active["telemetry_invalid"] = True
                        active["uncertain"] = True
                    else:
                        active["last_telemetry_at"] = now_val
                        active["last_telemetry_skew_clamped_s"] = val - now_val
                else:
                    active["last_telemetry_at"] = val
        if observed_card_seconds is not None:
            val = _as_finite_float(observed_card_seconds)
            if val is None or val < 0.0:
                active["telemetry_invalid"] = True
                active["uncertain"] = True
            else:
                active["observed_card_seconds"] = max(float(active["observed_card_seconds"]), val)
        return dict(active)

    def counted_card_seconds(self, now: float, *, observed_card_seconds: float | None = None,
                             last_telemetry_at: float | None = None) -> dict[str, Any]:
        active = self.state["active"]
        if active is None:
            return {"card_seconds": 0.0, "uncertain": False, "invalid_telemetry": False,
                    "source": "no_active_unit"}
        if observed_card_seconds is not None:
            val = _as_finite_float(observed_card_seconds)
            if val is None or val < 0.0:
                active["telemetry_invalid"] = True
                active["uncertain"] = True
            else:
                active["observed_card_seconds"] = max(float(active["observed_card_seconds"]), val)
        if last_telemetry_at is not None:
            val = _as_finite_float(last_telemetry_at)
            if val is None or val < 0.0:
                active["telemetry_invalid"] = True
                active["uncertain"] = True
            else:
                now_val = _as_finite_float(now)
                if now_val is not None and val > now_val:
                    if val - now_val > FUTURE_SKEW_TOLERANCE_S:
                        active["telemetry_invalid"] = True
                        active["uncertain"] = True
                    else:
                        active["last_telemetry_at"] = now_val
                        active["last_telemetry_skew_clamped_s"] = val - now_val
                else:
                    active["last_telemetry_at"] = val
        cards = len(active["held_cards"])
        observed = _as_finite_float(active.get("observed_card_seconds", 0.0))
        if observed is None or observed < 0.0:
            observed = 0.0
            active["telemetry_invalid"] = True
        started = _as_finite_float(active.get("started_at"))
        now_val = _as_finite_float(now)
        invalid = bool(active.get("telemetry_invalid"))
        uncertain = bool(active.get("uncertain")) or invalid
        if started is None or now_val is None:
            invalid = True
            uncertain = True
            counted = UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS
        else:
            elapsed_wall = max(0.0, now_val - started)
            held_card_wall = cards * elapsed_wall
            last = active.get("last_telemetry_at")
            if invalid:
                conservative = held_card_wall
            elif last is None:
                conservative = held_card_wall
                uncertain = True
            else:
                last_val = _as_finite_float(last)
                if last_val is not None and last_val > now_val and \
                        last_val - now_val <= FUTURE_SKEW_TOLERANCE_S:
                    active["last_telemetry_skew_clamped_s"] = last_val - now_val
                    last_val = now_val
                    active["last_telemetry_at"] = now_val
                if last_val is None or last_val < started or last_val > now_val:
                    invalid = True
                    active["telemetry_invalid"] = True
                    conservative = held_card_wall
                    uncertain = True
                else:
                    gap = max(0.0, now_val - last_val)
                    if gap > TELEMETRY_MAX_GAP_S:
                        uncertain = True
                    floor_at_telemetry = cards * max(0.0, last_val - started)
                    if observed + 1e-9 < floor_at_telemetry:
                        invalid = True
                        active["telemetry_invalid"] = True
                        active["telemetry_undercount"] = True
                        active["undercount_observed_card_seconds"] = observed
                        active["undercount_held_card_seconds_floor"] = floor_at_telemetry
                        active["uncertain"] = True
                        uncertain = True
                    conservative = max(observed + cards * gap, held_card_wall)
            counted = max(observed, conservative)
            if not math.isfinite(counted):
                invalid = True
                active["telemetry_invalid"] = True
                counted = UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS
                uncertain = True
        active["uncertain"] = bool(active.get("uncertain") or uncertain)
        return {"card_seconds": counted, "observed_card_seconds": observed,
                "uncertain": bool(active["uncertain"]), "invalid_telemetry": bool(invalid),
                "source": "conservative_max"}

    def watchdog(self, now: float, *, observed_card_seconds: float | None = None,
                 last_telemetry_at: float | None = None,
                 stop_hook: Callable[[str, str], Mapping[str, Any] | None] | None = None) -> dict[str, Any]:
        active = self.state["active"]
        if active is None:
            return {"action": "none", "reason": "no_active_unit"}
        if self.deadman is not None:
            self.deadman.heartbeat(now)
        counted = self.counted_card_seconds(now, observed_card_seconds=observed_card_seconds,
                                            last_telemetry_at=last_telemetry_at)
        card_seconds = counted["card_seconds"]
        result = {"action": "continue", "card_seconds": card_seconds,
                  "uncertain": counted["uncertain"],
                  "deadline_card_seconds": UNIT_DEADLINE_CARD_SECONDS,
                  "remaining_after_count_gpu_h": self.cap_gpu_h - (self.spent_gpu_h + card_seconds / 3600.0)}
        if counted["uncertain"]:
            self.state["uncertain_card_seconds"] = max(self.state["uncertain_card_seconds"], card_seconds)
        trigger = card_seconds + 1e-9 >= UNIT_DEADLINE_CARD_SECONDS or bool(counted.get("invalid_telemetry"))
        if self.cap_gpu_h - (self.spent_gpu_h + card_seconds / 3600.0) < R_GPU_H + H_GPU_H - 1e-9:
            trigger = True
        if trigger and not active["deadline_triggered"]:
            active["deadline_triggered"] = True
            if card_seconds + 1e-9 >= UNIT_DEADLINE_CARD_SECONDS:
                reason = "held_card_seconds_deadline"
            elif counted.get("invalid_telemetry") or active.get("telemetry_invalid"):
                reason = "invalid_or_untrusted_telemetry"
            else:
                reason = "balance_reserve_would_be_exhausted"
            self.state["stopped"] = True
            self.state["stop_reason"] = "budget_stop_" + reason
            active["stop_hook_called"] = True
            evidence = dict(active.get("evidence") or {})
            evidence.setdefault("interrupted", True)
            evidence.setdefault("scientific_outcome_assigned", False)
            active["evidence"] = evidence
            active["stop_hook_result"] = {}
            active["stop_hook_error"] = None
            # Persist STOP before calling the release/stop hook.
            self._event("budget_stop", unit_id=active["unit_id"], reason=reason,
                        card_seconds=card_seconds, uncertain=counted["uncertain"],
                        stop_hook_pending=stop_hook is not None,
                        stop_hook_result={}, stop_hook_error=None,
                        evidence_preserved=bool(evidence), scientific_outcome_assigned=False)
            hook_result: Mapping[str, Any] = {}
            if stop_hook is not None:
                try:
                    hook_result = dict(stop_hook(active["unit_id"], reason) or {})
                except Exception as exc:
                    active["stop_hook_error"] = f"{type(exc).__name__}: {exc}"
                    self.state["events"][-1]["stop_hook_pending"] = False
                    self.state["events"][-1]["stop_hook_error"] = active["stop_hook_error"]
                    self._save()
                    raise
                active["stop_hook_result"] = dict(hook_result)
                self.state["events"][-1]["stop_hook_result"] = dict(hook_result)
                self.state["events"][-1]["stop_hook_pending"] = False
                self._save()
            else:
                self.state["events"][-1]["stop_hook_pending"] = False
                self._save()
            result.update(action="budget_stop", reason=reason, unit_id=active["unit_id"],
                          stop_hook_result=dict(hook_result), interrupted=True,
                          scientific_outcome_assigned=False)
        elif active.get("deadline_triggered"):
            result.update(action="budget_stop", reason=self.state.get("stop_reason") or "budget_stop",
                          unit_id=active["unit_id"],
                          stop_hook_result=dict(active.get("stop_hook_result") or {}),
                          interrupted=True, scientific_outcome_assigned=False)
        self._save()
        return result

    def settle(self, unit_id: str, *, actual_card_seconds: float | None = None,
               status: str = "complete", outcome: Any = None,
               evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        active = self.state["active"]
        if active is None or active["unit_id"] != unit_id:
            raise ValueError("unit is not active")
        actual = _as_finite_float(actual_card_seconds) if actual_card_seconds is not None else None
        base_uncertain = (bool(active.get("deadline_triggered")) or bool(active.get("uncertain"))
                          or actual is None or actual < 0.0)
        if base_uncertain:
            charged = max(float(active["observed_card_seconds"]),
                          UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS)
        else:
            charged = actual
        if not math.isfinite(charged) or charged < 0.0:
            charged = UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS
            base_uncertain = True
        available_card_seconds = max(0.0, (self.cap_gpu_h - self.spent_gpu_h) * 3600.0)
        overrun = charged > available_card_seconds + 1e-6
        requested_card_seconds = charged
        if overrun:
            self.state["stopped"] = True
            self.state["stop_reason"] = "budget_stop_overrun_attempt"
            charged = available_card_seconds
        stopped_or_interrupted = (bool(active.get("deadline_triggered")) or bool(active.get("uncertain"))
                                  or bool(self.state["stopped"]) or overrun
                                  or status in {"interrupted", "stopped"})
        uncertain = bool(base_uncertain or overrun or stopped_or_interrupted)
        record = {
            "unit_id": unit_id, "status": status, "charged_card_seconds": charged,
            "charged_gpu_h": charged / 3600.0, "requested_card_seconds": requested_card_seconds,
            "overrun_clamped": bool(overrun), "uncertain": uncertain,
            "scientific_outcome_assigned": bool(
                not stopped_or_interrupted and status not in {"interrupted", "stopped"} and outcome is not None),
            "outcome": None if stopped_or_interrupted else (
                outcome if status not in {"interrupted", "stopped"} else None),
            "evidence": dict(evidence if evidence is not None else active.get("evidence") or {}),
            "settled_at": _now_iso(),
        }
        if stopped_or_interrupted:
            record["outcome"] = None
            record["scientific_outcome_assigned"] = False
            record["evidence"].setdefault("interrupted", True)
        self.state["spent_card_seconds"] += charged
        self.state["actual_spent_card_seconds"] = float(
            self.state.get("actual_spent_card_seconds", 0.0)) + requested_card_seconds
        self.state["outstanding_reserved_gpu_h"] = 0.0
        self.state["active"] = None
        if self.deadman is not None:
            self.deadman.stop()
        record["actual_card_seconds"] = requested_card_seconds
        record["actual_gpu_h"] = requested_card_seconds / 3600.0
        record["actual_spent_gpu_h"] = self.actual_spent_gpu_h
        self.state["units"].append(record)
        self._event("settled", unit_id=unit_id, status=status,
                    charged_gpu_h=record["charged_gpu_h"],
                    actual_gpu_h=record["actual_gpu_h"],
                    actual_spent_gpu_h=self.actual_spent_gpu_h,
                    uncertain=uncertain, spent_gpu_h=self.spent_gpu_h,
                    balance_gpu_h=self.balance_gpu_h, overrun_clamped=bool(overrun),
                    scientific_outcome_assigned=record["scientific_outcome_assigned"])
        return dict(record)

    def snapshot(self) -> dict[str, Any]:
        return {
            "cap_gpu_h": self.cap_gpu_h, "spent_gpu_h": self.spent_gpu_h,
            "actual_spent_gpu_h": self.actual_spent_gpu_h,
            "balance_gpu_h": self.balance_gpu_h,
            "outstanding_reserved_gpu_h": self.state["outstanding_reserved_gpu_h"],
            "stopped": self.state["stopped"], "stop_reason": self.state["stop_reason"],
            "units": list(self.state["units"]), "active": self.state["active"],
        }


# ---- §4F enforced refit/audit/campaign limits (Science stage REVISE item 5) ----
REFIT_CAP_GPU_H = 2.0
REFIT_IDS = ("K", "P")
AUDIT_CAP_CPU_H = 48.0
AUDIT_FIT_CEILING_S = 9.213626373626374
AUDIT_FITS_PER_START = 50
AUDIT_FITS_TOTAL = 18200
AUDIT_UNIT_CEILING_S = AUDIT_FITS_PER_START * AUDIT_FIT_CEILING_S
AUDIT_RECOVERY_RESERVE_S = AUDIT_UNIT_CEILING_S
CAMPAIGN_MANAGER_CALL_CAP = 80
CAMPAIGN_RUN_CAP = 20
CAMPAIGN_FORECAST_CAP = 80
CAMPAIGN_CAPS = {
    "manager_calls": CAMPAIGN_MANAGER_CALL_CAP,
    "runs": CAMPAIGN_RUN_CAP,
    "forecasts": CAMPAIGN_FORECAST_CAP,
}
REFIT_SCHEMA = "b4f_refit_guard/v1"
AUDIT_SCHEMA = "b4f_audit_guard/v1"
CAMPAIGN_SCHEMA = "b4f_campaign_limits/v1"


class B4FRefitGuard:
    """Enforce the two one-time locked refits (cap 2 GPU-h total, one attempt each)."""

    def __init__(self, state_path: str | Path | None = None, *, cap_gpu_h: float = REFIT_CAP_GPU_H):
        self.state_path = Path(state_path) if state_path else None
        self.cap_gpu_h = float(cap_gpu_h)
        self.state: dict[str, Any] = {
            "schema": REFIT_SCHEMA, "cap_gpu_h": self.cap_gpu_h,
            "charged_gpu_h": 0.0, "actual_gpu_h": 0.0,
            "attempts": {}, "units": [], "stopped": False, "stop_reason": None,
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != REFIT_SCHEMA:
                raise ValueError("refit guard schema differs")
            self.state = loaded

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def admit(self, refit_id: str, now: float, *,
              projected_gpu_h: float = 0.0) -> dict[str, Any]:
        if refit_id not in REFIT_IDS:
            raise B4FBudgetStop(f"unknown refit id {refit_id!r}")
        if self.state["stopped"]:
            raise B4FBudgetStop(self.state["stop_reason"] or "refit_guard_stopped")
        if refit_id in self.state["attempts"]:
            raise B4FBudgetStop(f"refit {refit_id} is a consumed one-time operation; no repeat")
        remaining = self.cap_gpu_h - float(self.state["charged_gpu_h"])
        projected = max(0.0, float(projected_gpu_h))
        if projected > remaining + 1e-12:
            self.state["stopped"] = True
            self.state["stop_reason"] = "refit_cap_exceeded"
            self._save()
            raise B4FBudgetStop("refit admission exceeds the 2 GPU-h refit cap")
        self.state["attempts"][refit_id] = {"started_at": float(now),
                                           "projected_gpu_h": projected, "status": "active"}
        self.state["units"].append({"refit_id": refit_id, "event": "admitted",
                                    "at": _now_iso()})
        self._save()
        return {"refit_id": refit_id, "remaining_gpu_h_before": remaining,
                "projected_gpu_h": projected}

    def settle(self, refit_id: str, *, actual_gpu_h: float, status: str = "complete") -> dict[str, Any]:
        attempt = self.state["attempts"].get(refit_id)
        if not attempt or attempt.get("status") != "active":
            raise B4FBudgetStop(f"refit {refit_id} is not active")
        actual = float(actual_gpu_h)
        if not math.isfinite(actual) or actual < 0.0:
            actual = self.cap_gpu_h
        remaining = self.cap_gpu_h - float(self.state["charged_gpu_h"])
        overrun = actual > remaining + 1e-9
        charged = min(actual, max(0.0, remaining))
        if overrun:
            self.state["stopped"] = True
            self.state["stop_reason"] = "refit_cap_overrun"
        self.state["charged_gpu_h"] = float(self.state["charged_gpu_h"]) + charged
        self.state["actual_gpu_h"] = float(self.state["actual_gpu_h"]) + actual
        attempt.update({"status": status, "actual_gpu_h": actual,
                        "charged_gpu_h": charged, "settled_at": _now_iso()})
        record = {"refit_id": refit_id, "status": status, "actual_gpu_h": actual,
                  "charged_gpu_h": charged, "overrun_clamped": bool(overrun),
                  "charged_gpu_h_total": self.state["charged_gpu_h"],
                  "actual_gpu_h_total": self.state["actual_gpu_h"],
                  "remaining_gpu_h": self.cap_gpu_h - float(self.state["charged_gpu_h"])}
        self.state["units"].append({"refit_id": refit_id, "event": "settled",
                                    "at": _now_iso(), **record})
        self._save()
        return record

    def snapshot(self) -> dict[str, Any]:
        return dict(self.state)


class B4FAuditGuard:
    """Enforce the audit cap (48 CPU-h), 50 fits/start, 18,200 total, single-use units."""

    def __init__(self, state_path: str | Path | None = None, *, cap_cpu_h: float = AUDIT_CAP_CPU_H):
        self.state_path = Path(state_path) if state_path else None
        self.cap_cpu_h = float(cap_cpu_h)
        self.state: dict[str, Any] = {
            "schema": AUDIT_SCHEMA, "cap_cpu_h": self.cap_cpu_h,
            "charged_cpu_h": 0.0, "actual_cpu_h": 0.0,
            "fits_used": 0, "units": {}, "events": [],
            "stopped": False, "stop_reason": None,
            "constants": {
                "fit_ceiling_s": AUDIT_FIT_CEILING_S,
                "fits_per_start": AUDIT_FITS_PER_START,
                "fits_total": AUDIT_FITS_TOTAL,
                "unit_ceiling_s": AUDIT_UNIT_CEILING_S,
                "recovery_reserve_s": AUDIT_RECOVERY_RESERVE_S,
                "admission_reserve_cpu_h": (AUDIT_UNIT_CEILING_S + AUDIT_RECOVERY_RESERVE_S) / 3600.0,
            },
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != AUDIT_SCHEMA:
                raise ValueError("audit guard schema differs")
            self.state = loaded

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def _remaining_cpu_h(self) -> float:
        return self.cap_cpu_h - float(self.state["charged_cpu_h"])

    @staticmethod
    def _start_id(unit_id: str) -> str:
        return re.sub(r"__a\d+$", "", str(unit_id))

    def _start_units(self, unit_id: str) -> list[tuple[str, Mapping[str, Any]]]:
        start_id = self._start_id(unit_id)
        return [(uid, unit) for uid, unit in self.state["units"].items()
                if self._start_id(uid) == start_id]

    def _start_fits(self, unit_id: str) -> int:
        return sum(len(unit.get("fits") or []) for _uid, unit in self._start_units(unit_id))

    def can_admit_unit(self, unit_id: str) -> dict[str, Any]:
        reserve = (AUDIT_UNIT_CEILING_S + AUDIT_RECOVERY_RESERVE_S) / 3600.0
        if self.state["stopped"]:
            return {"admit": False, "reason": self.state["stop_reason"], "remaining_cpu_h": self._remaining_cpu_h()}
        if unit_id in self.state["units"]:
            return {"admit": False, "reason": "audit_unit_already_consumed", "remaining_cpu_h": self._remaining_cpu_h()}
        prior = self._start_units(unit_id)
        if len(prior) >= 2:
            return {"admit": False, "reason": "audit_retry_allowance_exhausted",
                    "remaining_cpu_h": self._remaining_cpu_h()}
        if prior and any(len(u.get("fits") or []) > 0 for _uid, u in prior):
            return {"admit": False, "reason": "audit_start_already_has_fits",
                    "remaining_cpu_h": self._remaining_cpu_h()}
        if self._start_fits(unit_id) >= AUDIT_FITS_PER_START:
            return {"admit": False, "reason": "audit_fits_per_start_reached",
                    "remaining_cpu_h": self._remaining_cpu_h()}
        if int(self.state["fits_used"]) >= AUDIT_FITS_TOTAL:
            return {"admit": False, "reason": "audit_fits_total_reached", "remaining_cpu_h": self._remaining_cpu_h()}
        ok = self._remaining_cpu_h() + 1e-12 >= reserve
        return {"admit": bool(ok), "reason": "ok" if ok else "insufficient_audit_reserve",
                "remaining_cpu_h": self._remaining_cpu_h(), "required_cpu_h": reserve,
                "start_id": self._start_id(unit_id), "start_fits_used": self._start_fits(unit_id)}

    def admit_unit(self, unit_id: str, now: float) -> dict[str, Any]:
        decision = self.can_admit_unit(unit_id)
        if not decision["admit"]:
            if decision["reason"] in ("insufficient_audit_reserve", "audit_fits_per_start_reached",
                                      "audit_start_already_has_fits",
                                      "audit_retry_allowance_exhausted") and not self.state["stopped"]:
                self.state["stopped"] = True
                self.state["stop_reason"] = "audit_stop_fit_count_cap" if "fit" in decision["reason"] else "audit_stop_before_admission"
                self._save()
            raise B4FBudgetStop(f"audit unit {unit_id} refused: {decision['reason']}")
        self.state["units"][unit_id] = {"started_at": float(now), "fits": [], "status": "active",
                                        "start_id": self._start_id(unit_id)}
        self.state["events"].append({"at": _now_iso(), "event": "unit_admitted",
                                     "unit_id": unit_id, "start_id": self._start_id(unit_id),
                                     "remaining_cpu_h": decision["remaining_cpu_h"],
                                     "start_fits_used": self._start_fits(unit_id)})
        self._save()
        return decision

    def charge_fit(self, unit_id: str, *, cpu_seconds: float) -> dict[str, Any]:
        unit = self.state["units"].get(unit_id)
        if not unit or unit.get("status") != "active":
            raise B4FBudgetStop(f"audit unit {unit_id} is not active")
        if self._start_fits(unit_id) >= AUDIT_FITS_PER_START:
            self.state["stopped"] = True
            self.state["stop_reason"] = "audit_stop_fit_count_cap"
            self._save()
            raise B4FBudgetStop("audit start fit count exceeds 50")
        if int(self.state["fits_used"]) >= AUDIT_FITS_TOTAL:
            self.state["stopped"] = True
            self.state["stop_reason"] = "audit_stop_total_fits_cap"
            self._save()
            raise B4FBudgetStop("audit total fit cap reached")
        seconds = float(cpu_seconds)
        if not math.isfinite(seconds) or seconds < 0.0 or seconds > AUDIT_FIT_CEILING_S + 1e-9:
            self.state["stopped"] = True
            self.state["stop_reason"] = "audit_stop_fit_ceiling"
            self._save()
            raise B4FBudgetStop("audit fit exceeds the enforced per-fit ceiling")
        remaining_s = max(0.0, self._remaining_cpu_h() * 3600.0)
        overrun = seconds > remaining_s + 1e-9
        charged_s = min(seconds, remaining_s)
        if overrun:
            self.state["stopped"] = True
            self.state["stop_reason"] = "audit_stop_cap_overrun"
        self.state["charged_cpu_h"] = float(self.state["charged_cpu_h"]) + charged_s / 3600.0
        self.state["actual_cpu_h"] = float(self.state["actual_cpu_h"]) + seconds / 3600.0
        self.state["fits_used"] = int(self.state["fits_used"]) + 1
        fit = {"fit_index": len(unit["fits"]), "cpu_seconds": seconds,
               "charged_cpu_seconds": charged_s, "overrun_clamped": bool(overrun)}
        unit["fits"].append(fit)
        self._save()
        return {**fit, "charged_cpu_h_total": self.state["charged_cpu_h"],
                "actual_cpu_h_total": self.state["actual_cpu_h"],
                "fits_used": self.state["fits_used"],
                "remaining_cpu_h": self._remaining_cpu_h()}

    def settle_unit(self, unit_id: str, *, status: str = "complete") -> dict[str, Any]:
        unit = self.state["units"].get(unit_id)
        if not unit or unit.get("status") != "active":
            raise B4FBudgetStop(f"audit unit {unit_id} is not active")
        unit["status"] = status
        unit["settled_at"] = _now_iso()
        record = {"unit_id": unit_id, "status": status, "fits": len(unit["fits"]),
                  "charged_cpu_h_total": self.state["charged_cpu_h"],
                  "actual_cpu_h_total": self.state["actual_cpu_h"],
                  "remaining_cpu_h": self._remaining_cpu_h()}
        self.state["events"].append({"at": _now_iso(), "event": "unit_settled", **record})
        self._save()
        return record

    def snapshot(self) -> dict[str, Any]:
        return dict(self.state)


class B4FCampaignLimits:
    """Enforce per-campaign caps on manager calls (80), runs (20) and forecasts (80)."""

    def __init__(self, campaign_id: str, *, start_audit_counter: dict[str, Any] | None = None):
        if not campaign_id:
            raise ValueError("campaign_id is required")
        self.campaign_id = str(campaign_id)
        self.counts = {key: 0 for key in CAMPAIGN_CAPS}
        self.audit_fits = 0
        self.start_audit_counter = start_audit_counter

    def _charge(self, key: str, amount: int = 1) -> int:
        cap = CAMPAIGN_CAPS[key]
        new = self.counts[key] + int(amount)
        if new > cap:
            raise B4FBudgetStop(f"campaign {self.campaign_id} {key} cap {cap} exceeded")
        self.counts[key] = new
        return new

    def manager_call(self) -> int:
        return self._charge("manager_calls")

    def worker_run(self) -> int:
        return self._charge("runs")

    def sidecar_forecast(self) -> int:
        return self._charge("forecasts")

    def audit_fit(self, amount: int = 1) -> int:
        if self.start_audit_counter is not None:
            current = int(self.start_audit_counter.get("fits", 0))
            new = current + int(amount)
            if new > AUDIT_FITS_PER_START:
                raise B4FBudgetStop("§4F audit fit limit 50 per start exceeded")
            self.start_audit_counter["fits"] = new
            self.audit_fits = new
            return new
        new = self.audit_fits + int(amount)
        if new > AUDIT_FITS_PER_START:
            raise B4FBudgetStop("§4F audit fit limit 50 per start exceeded")
        self.audit_fits = new
        return new

    def snapshot(self) -> dict[str, Any]:
        return {"schema": CAMPAIGN_SCHEMA, "campaign_id": self.campaign_id,
                "counts": dict(self.counts), "caps": dict(CAMPAIGN_CAPS),
                "audit_fits": self.audit_fits,
                "start_audit_counter": dict(self.start_audit_counter) if self.start_audit_counter else None,
                "audit_fits_cap": AUDIT_FITS_PER_START}
