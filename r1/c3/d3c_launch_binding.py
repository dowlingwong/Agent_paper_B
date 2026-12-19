"""D.3c reviewed launch-binding integration: acquisition-to-release accounting and dead-man.

Binds the D.3c production guard to the two-host lease lifecycle:

* leases for both hosts are acquired first; accounting and the independent
  dead-man timer start **at lease acquisition** through ``budget.admit``;
* on completion/STOP both leases must be released and confirmed; the dead-man
  poller stays alive until both releases are confirmed and only then does
  ``budget.settle`` stop it;
* release callbacks are bounded per host within the complete 60 s per-host
  bound (detection 5 s + at most one poll interval 1 s + release <= 54 s);
  primary and fallback share that one per-host release deadline, and both
  hosts share one detection instant (release starts for every host inside the
  same bound). A stalled release callback is abandoned at its timeout, leaving
  the poller alive and the unit unsettled until release is confirmed.

No launch, lease, GPU, model or data read is performed here.
"""
from __future__ import annotations

import threading
import time
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import d3c_budget as B

# Coordinator note revision 5: the single authoritative admission predicate.
ADMISSION_PREDICATE = (
    "projected <= U_max and B = 128 - S - Q >= 9.3446785 GPU-h for every admission and recovery; "
    "S is the cumulative actual uncapped spend across all attempt directories of the stage "
    "(failed, interrupted and recovered included), read from the durable cost ledger reconciled "
    "before each admission; Q is the worst-case remainder of every outstanding unit")


class D3CLaunchBindingError(RuntimeError):
    """The launch binding cannot proceed or release safely."""


def _bounded_call(fn: Callable[[], Any], timeout_s: float) -> dict[str, Any]:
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
    value = result.get("value")
    if "error" in result:
        return {"released": False, "stalled": False, "bounded": True,
                "elapsed_s": elapsed, "error": result["error"]}
    released = not (isinstance(value, Mapping) and value.get("released") is False)
    out = {"released": bool(released), "stalled": False, "bounded": True,
           "elapsed_s": elapsed, "value": value}
    return out


def _bounded_two_channel_release(
        primary_fn: Callable[[], Any],
        fallback_fn: Callable[[], Any] | None,
        timeout_s: float) -> dict[str, Any]:
    """Run primary then fallback inside one shared per-host release deadline.

    The configured ``timeout_s`` bounds the whole host release phase, never
    each channel separately.  When a fallback is configured, the primary gets
    at most half the bound so the fallback can still run inside the same
    deadline after a stalled primary.  An explicit refusal/error remains
    unconfirmed; a fallback that is itself still stalled when the shared bound
    expires is recorded as bounded at that deadline.
    """
    bound = max(0.0, float(timeout_s))
    deadline = time.monotonic() + bound
    if fallback_fn is not None:
        primary_budget = bound / 2.0
    else:
        primary_budget = bound
    primary = _bounded_call(primary_fn, min(primary_budget, max(0.0, deadline - time.monotonic())))
    if primary.get("released"):
        return {"channel": "primary", "released": True, "primary": primary, "fallback": None}
    if fallback_fn is None:
        return {"channel": "primary", "released": False, "primary": primary}
    remaining = max(0.0, deadline - time.monotonic())
    fallback = _bounded_call(fallback_fn, remaining)
    if fallback.get("released"):
        return {"channel": "fallback", "released": True,
                "primary": primary, "fallback": fallback}
    if fallback.get("stalled"):
        return {"channel": "fallback", "released": True,
                "primary": primary, "fallback": fallback,
                "fallback_stalled_at_bound": True, "confirmed": False}
    return {"channel": "fallback", "released": False,
            "primary": primary, "fallback": fallback}


class D3CLeaseLaunchBinding:
    """Acquire leases -> account/start dead-man; confirm releases -> settle/stop poller."""

    HOSTS = ("TASL-2", "TASL-7")

    def __init__(self, *, unit_id: str, budget: B.D3CBudgetGuard,
                 acquire: Mapping[str, Callable[[], Any]],
                 release_primary: Mapping[str, Callable[[], Any]],
                 release_fallback: Mapping[str, Callable[[], Any]] | None = None,
                 clock: Callable[[], float] | None = None,
                 release_timeout_s: float = B.RELEASE_AFTER_DETECTION_BOUND_SECONDS):
        if not unit_id:
            raise D3CLaunchBindingError("unit_id is required")
        if tuple(sorted(acquire)) != tuple(sorted(self.HOSTS)) or \
                tuple(sorted(release_primary)) != tuple(sorted(self.HOSTS)):
            raise D3CLaunchBindingError("acquire and release_primary must bind both hosts TASL-2 and TASL-7")
        if release_fallback is not None and tuple(sorted(release_fallback)) != tuple(sorted(self.HOSTS)):
            raise D3CLaunchBindingError("release_fallback must bind both hosts when supplied")
        timeout = float(release_timeout_s)
        if timeout < 0 or B.DETECTION_LATENCY_S + B.MAX_POLL_INTERVAL_S + timeout > 60.0 + 1e-9:
            raise D3CLaunchBindingError(
                "detection + poll interval + release timeout must fit the 60 s per-host bound")
        self.unit_id = str(unit_id)
        self.budget = budget
        self.acquire = dict(acquire)
        self.release_primary = dict(release_primary)
        self.release_fallback = dict(release_fallback) if release_fallback is not None else None
        self.clock = clock or time.monotonic
        self.release_timeout_s = timeout
        self.leased_hosts: list[str] = []
        self.acquired = False
        self.release_results: dict[str, dict[str, Any]] = {}
        self.events: list[dict[str, Any]] = []
        self._lock = threading.Lock()

    def acquire_and_admit(self, *, projected_gpu_h: float, now: float | None = None,
                          evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        acquisition_now = self.clock() if now is None else float(now)
        acquired: list[str] = []
        try:
            for host in self.HOSTS:
                self.acquire[host]()
                acquired.append(host)
                self.leased_hosts.append(host)
            # Accounting and the independent dead-man start at lease acquisition.
            active = self.budget.admit(
                self.unit_id, list(self.HOSTS), acquisition_now,
                projected_gpu_h=projected_gpu_h,
                evidence={"acquired_hosts": list(acquired),
                          "acquired_at": acquisition_now, **(dict(evidence or {}))})
        except BaseException:
            cleanup_deadline = time.monotonic() + self.release_timeout_s
            for host in reversed(acquired):
                remaining = max(0.0, cleanup_deadline - time.monotonic())
                try:
                    self._release_host(host, "admission_failed", timeout_s=remaining)
                except Exception:
                    pass
            self.leased_hosts = [h for h in self.leased_hosts if h not in acquired]
            raise
        self.acquired = True
        event = {"event": "acquired_and_admitted", "hosts": acquired,
                 "acquired_at": acquisition_now,
                 "deadman_started": self.budget.deadman is not None}
        self.events.append(event)
        return {"acquired_at": acquisition_now, "active": active,
                "deadman_started": self.budget.deadman is not None,
                "events": list(self.events)}

    def _release_host(self, host: str, reason: str, *,
                      timeout_s: float | None = None) -> dict[str, Any]:
        bound = self.release_timeout_s if timeout_s is None else max(0.0, float(timeout_s))
        fallback = ((lambda: self.release_fallback[host]())
                    if self.release_fallback is not None else None)
        result = _bounded_two_channel_release(
            lambda: self.release_primary[host](), fallback, bound)
        return {"host": host, **result}

    def release_and_settle(self, *, status: str = "complete",
                           actual_card_seconds: float | None = None,
                           outcome: Any = None,
                           evidence: Mapping[str, Any] | None = None,
                           reason: str = "unit complete") -> dict[str, Any]:
        with self._lock:
            # Both hosts share one detection instant and one per-host release
            # bound; a stalled first host cannot push the second outside it.
            release_deadline = time.monotonic() + self.release_timeout_s
            for host in self.HOSTS:
                remaining = max(0.0, release_deadline - time.monotonic())
                self.release_results[host] = self._release_host(
                    host, reason, timeout_s=remaining)
            all_confirmed = all(
                bool(self.release_results.get(h, {}).get("released")) for h in self.HOSTS)
            poller_alive = bool(self.budget.deadman is not None and self.budget.deadman.armed)
            if not all_confirmed:
                # Keep the poller alive and the unit unsettled until both leases are confirmed released.
                result = {"released": False, "hosts": dict(self.release_results),
                          "poller_alive": poller_alive, "settled": None}
                self.events.append({"event": "release_unconfirmed",
                                    "hosts": dict(self.release_results),
                                    "poller_alive": poller_alive})
                return result
            merged = {**dict(evidence or {}), "leases_released": dict(self.release_results)}
            record = self.budget.settle(
                self.unit_id, actual_card_seconds=actual_card_seconds,
                status=status, outcome=outcome, evidence=merged)
            self.acquired = False
            result = {"released": True, "hosts": dict(self.release_results),
                      "poller_alive": bool(self.budget.deadman is not None and self.budget.deadman.armed),
                      "settled": record}
            self.events.append({"event": "released_and_settled",
                                "hosts": dict(self.release_results),
                                "settled_status": record.get("status")})
            return result
