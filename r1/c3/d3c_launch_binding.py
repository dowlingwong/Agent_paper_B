"""D.3c reviewed launch-binding integration: acquisition-to-release accounting and dead-man.

Binds the D.3c production guard to the two-host lease lifecycle using the
canonical ``r1.c3.bc_lease_guard`` release/dead-man implementation:

* leases for both hosts are acquired first; accounting and the independent
  dead-man timer start **at lease acquisition** through ``budget.admit``;
* the launch binding refuses to acquire unless the budget guard requires and
  has completed ledger reconciliation;
* on completion/STOP both leases must be released and confirmed; a stall or a
  refusal is unconfirmed, keeping the dead-man poller alive and the unit
  unsettled until both leases are confirmed released;
* release callbacks are bounded per host within the complete 60 s per-host
  bound (detection 5 s + at most one poll interval 1 s + release <= 54 s);
  primary and fallback share one per-host release deadline, and both hosts
  run from one detection instant;
* failure cleanup during acquisition is bounded from one detection instant.

No launch, lease, GPU, model or data read is performed here.
"""
from __future__ import annotations

import threading
import time
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import d3c_budget as B
from r1.c3 import bc_lease_guard as BG

# Coordinator note revision 5: the single authoritative admission predicate.
ADMISSION_PREDICATE = (
    "projected <= U_max and B = 128 - S - Q >= 9.3446785 GPU-h for every admission and recovery; "
    "S is the cumulative actual uncapped spend across all attempt directories of the stage "
    "(failed, interrupted and recovered included), read from the durable cost ledger reconciled "
    "before each admission; Q is the worst-case remainder of every outstanding unit")


class D3CLaunchBindingError(RuntimeError):
    """The launch binding cannot proceed or release safely."""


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

    def _require_reconciled_budget(self) -> None:
        if not getattr(self.budget, "require_reconciled_ledger", False):
            raise D3CLaunchBindingError(
                "budget guard does not require a reconciled ledger")
        if not self.budget.state.get("ledger_reconciled"):
            raise D3CLaunchBindingError("budget guard ledger is unreconciled")
        if not getattr(self.budget, "_reconciled_this_process", False):
            raise D3CLaunchBindingError(
                "budget guard ledger was not reconciled in this process")

    def acquire_and_admit(self, *, projected_gpu_h: float, now: float | None = None,
                          evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        # Bindings must not be able to admit against an unreconciled guard.
        self._require_reconciled_budget()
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
            if acquired:
                primary_map = {h: (lambda h=h: self.release_primary[h]())
                               for h in reversed(acquired)}
                fallback_map = ({h: (lambda h=h: self.release_fallback[h]())
                                 for h in reversed(acquired)}
                                if self.release_fallback is not None else None)
                try:
                    BG.bounded_release_hosts(
                        list(reversed(acquired)), primary_map, fallback_map,
                        self.release_timeout_s)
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
        primary_map = {host: (lambda h=host: self.release_primary[h]())}
        fallback_map = ({host: (lambda h=host: self.release_fallback[h]())}
                        if self.release_fallback is not None else None)
        results = BG.bounded_release_hosts([host], primary_map, fallback_map, bound)
        return results[host]

    def release_and_settle(self, *, status: str = "complete",
                           actual_card_seconds: float | None = None,
                           outcome: Any = None,
                           evidence: Mapping[str, Any] | None = None,
                           reason: str = "unit complete") -> dict[str, Any]:
        with self._lock:
            if (status in {"stopped", "interrupted"}
                    or self.budget.state.get("stopped")):
                if not self.budget.state.get("stopped"):
                    self.budget.persist_stop_before_release(
                        self.unit_id, status,
                        stop_reason="budget_stop_" + str(status))
            # Both hosts share one detection instant and one per-host release
            # bound; release runs concurrently so no host waits behind another.
            primary_map = {h: (lambda h=h: self.release_primary[h]())
                           for h in self.HOSTS}
            fallback_map = ({h: (lambda h=h: self.release_fallback[h]())
                             for h in self.HOSTS}
                            if self.release_fallback is not None else None)
            results = BG.bounded_release_hosts(
                self.HOSTS, primary_map, fallback_map, self.release_timeout_s)
            self.release_results = dict(results)
            all_confirmed = all(
                bool(results.get(h, {}).get("released"))
                and bool(results.get(h, {}).get("confirmed"))
                for h in self.HOSTS)
            poller_alive = bool(self.budget.deadman is not None
                                and self.budget.deadman.armed)
            if not all_confirmed:
                # Keep the poller alive and the unit unsettled until both leases
                # are confirmed released.
                result = {"released": False, "hosts": dict(results),
                          "poller_alive": poller_alive, "settled": None}
                self.events.append({"event": "release_unconfirmed",
                                    "hosts": dict(results),
                                    "poller_alive": poller_alive})
                return result
            merged = {**dict(evidence or {}), "leases_released": dict(results)}
            record = self.budget.settle(
                self.unit_id, actual_card_seconds=actual_card_seconds,
                status=status, outcome=outcome, evidence=merged)
            self.acquired = False
            result = {"released": True, "hosts": dict(results),
                      "poller_alive": bool(self.budget.deadman is not None
                                           and self.budget.deadman.armed),
                      "settled": record}
            self.events.append({"event": "released_and_settled",
                                "hosts": dict(results),
                                "settled_status": record.get("status")})
            return result
