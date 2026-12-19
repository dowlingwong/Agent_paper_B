"""D.3c reviewed launch-binding integration: acquisition-to-release accounting and dead-man.

Binds the D.3c production guard to the two-host lease lifecycle using the
canonical ``r1.c3.bc_lease_guard`` release/dead-man implementation:

* accounting and the independent dead-man timer start **at the first host
  acquisition, before admit**, so a stalled second acquisition or failed admit
  is already covered; ``complete_acquisition`` finalizes the admitted unit;
* the launch binding refuses to acquire unless the budget guard requires and
  has completed ledger reconciliation;
* on completion/STOP both leases must be released and confirmed; a stall or a
  refusal is unconfirmed, keeping the dead-man poller alive and the unit
  unsettled until both leases are confirmed released;
* release callbacks are bounded per host within the complete 60 s per-host
  bound (detection 5 s + at most one poll interval 1 s + release <= 54 s);
  primary and fallback share one per-host release deadline, and both hosts
  run from one detection instant;
* failure cleanup during acquisition is bounded from one detection instant;
  until release of every acquired lease is confirmed, the ledger charges up to
  the callback-independent hard bound min(U_max + H, both host-side limits);
* the host-side hard limit (``HOST_HARD_LIMIT_S`` = U_max/2 hosts + 60 s) wraps
  the GPU process via ``timeout -k`` or ``systemd-run RuntimeMaxSec``.

No launch, lease, GPU, model or data read is performed here.
"""
from __future__ import annotations

import threading
import time
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import d3c_budget as B
from r1.c3 import bc_lease_guard as BG

HOST_HARD_LIMIT_S = B.HOST_HARD_LIMIT_S
HARD_CHARGE_BOUND_CARD_SECONDS = B.HARD_CHARGE_BOUND_CARD_SECONDS
host_hard_limit_argv = B.host_hard_limit_argv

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
        self.last_abort_result: dict[str, Any] | None = None
        self.pending_abort: dict[str, Any] | None = None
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
        if getattr(self.budget, "require_external_sources", False):
            recon = self.budget.state.get("ledger_reconciliation") or {}
            if recon.get("external_sources_verified") is not True or \
                    recon.get("scheduler_actual_gpu_h") is None or \
                    recon.get("lease_actual_gpu_h") is None:
                raise D3CLaunchBindingError(
                    "budget guard ledger lacks external lease and scheduler reconciliation")

    def _abort_acquisition(self, acquired: list[str], reason: str) -> dict[str, Any]:
        """Persist STOP, release acquired leases within bound, and settle or charge unconfirmed.

        Runs with the dead-man and accounting already active from the first
        acquisition.  If any acquired host release is unconfirmed the poller
        stays alive, the unit remains active/unsettled and the ledger charges the
        callback-independent hard bound.
        """
        active = self.budget.state.get("active") or {}
        pending = self.pending_abort
        if pending is not None:
            acquired = list(pending.get("acquired") or acquired)
            reason = str(pending.get("reason") or reason)
        already_stopped = bool(self.budget.state.get("stopped"))
        if not already_stopped:
            self.budget.persist_stop_before_release(
                self.unit_id, "acquisition_failed", stop_reason="budget_stop_admission_failed",
                extra={"acquisition_failed": True, "reason": reason,
                       "acquired_hosts": list(acquired)}, mark_deadline=False)
        zero_exposure = {"proposer_requests": 0, "sidecar_requests": 0,
                         "campaign_ledger_records": 0, "data_reads": 0, "audit_reads": 0,
                         "no_proposer_request": True, "no_sidecar_request": True,
                         "no_campaign_ledger_record": True, "no_data_read": True,
                         "no_audit_read": True}
        if not acquired:
            record = self.budget.settle(
                self.unit_id, actual_card_seconds=0.0, status="admission_failed",
                outcome=None,
                evidence={"admission_failed": True, "receipt_kind":
                          "zero_exposure_admission_failure_receipt",
                          "abort_reason": reason, "acquired_hosts": [],
                          "zero_exposure": zero_exposure})
            self.acquired = False
            if self.budget.deadman is not None:
                self.budget.deadman.stop()
            self.budget.deadman = None
            result = {"released": True, "hosts": {}, "poller_alive": False,
                      "settled": record, "zero_exposure": zero_exposure}
            self.events.append({"event": "acquisition_aborted_no_host",
                                "reason": reason, "settled_status": record.get("status")})
            return result
        primary_map = {h: (lambda h=h: self.release_primary[h]()) for h in acquired}
        fallback_map = ({h: (lambda h=h: self.release_fallback[h]())
                         for h in acquired} if self.release_fallback is not None else None)
        results = BG.bounded_release_hosts(acquired, primary_map, fallback_map,
                                           self.release_timeout_s)
        self.release_results = dict(results)
        all_confirmed = all(results.get(h, {}).get("released")
                            and results.get(h, {}).get("confirmed") for h in acquired)
        poller_alive = bool(self.budget.deadman is not None
                            and self.budget.deadman.armed)
        if not all_confirmed:
            bound = self.budget.mark_release_unconfirmed(self.unit_id, results)
            # The failed admission is settled only after every acquired lease
            # release is confirmed.  Until then keep the poller alive and the
            # unit active/unsettled, charging the callback-independent hard bound.
            self.pending_abort = {
                "acquired": list(acquired), "reason": reason,
                "zero_exposure": zero_exposure, "charge_bound": bound,
                "hosts": dict(results)}
            self.acquired = False
            self.events.append({"event": "acquisition_abort_release_unconfirmed",
                                "hosts": dict(results), "poller_alive": poller_alive,
                                "active_retained": True,
                                "charge_bound_card_seconds":
                                    bound["charge_bound_card_seconds"]})
            return {"released": False, "hosts": dict(results),
                    "poller_alive": poller_alive, "settled": None,
                    "release_unconfirmed": True, "charge_bound": bound,
                    "zero_exposure": zero_exposure}
        started = active.get("started_at")
        try:
            elapsed = max(0.0, float(self.clock()) - float(started)) if started is not None else 0.0
        except (TypeError, ValueError):
            elapsed = 0.0
        record = self.budget.settle(
            self.unit_id, actual_card_seconds=elapsed * len(acquired),
            status="admission_failed", outcome=None,
            evidence={"admission_failed": True, "receipt_kind":
                      "zero_exposure_admission_failure_receipt",
                      "abort_reason": reason, "acquired_hosts": list(acquired),
                      "leases_released": dict(results),
                      **({"prior_release_unconfirmed": True,
                          "prior_release_result": dict(pending.get("hosts") or {})}
                         if pending is not None else {}),
                      "zero_exposure": zero_exposure})
        self.acquired = False
        self.pending_abort = None
        if self.budget.deadman is not None:
            self.budget.deadman.stop()
        self.budget.deadman = None
        result = {"released": True, "hosts": dict(results), "poller_alive": poller_alive,
                  "settled": record, "zero_exposure": zero_exposure}
        self.events.append({"event": "acquisition_aborted",
                            "reason": reason, "settled_status": record.get("status")})
        return result

    def acquire_and_admit(self, *, projected_gpu_h: float, now: float | None = None,
                          evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        # Bindings must not be able to admit against an unreconciled guard.
        self._require_reconciled_budget()
        acquisition_now = self.clock() if now is None else float(now)
        acquired: list[str] = []
        # Accounting and the independent dead-man start at the FIRST host
        # acquisition, before admit(): a stalled second acquisition or a failed
        # admit is already covered by the poller, reservation Q and hard bound.
        initial = {"acquired_hosts": [], "acquired_at": acquisition_now,
                   "acquisition_started": True, **(dict(evidence or {}))}
        active = self.budget.begin_acquisition(
            self.unit_id, list(self.HOSTS), acquisition_now,
            projected_gpu_h=projected_gpu_h, evidence=initial)
        try:
            for host in self.HOSTS:
                self.acquire[host]()
                acquired.append(host)
                self.leased_hosts.append(host)
                self.budget.note_host_acquired(self.unit_id, host, now=self.clock())
            active = self.budget.complete_acquisition(
                self.unit_id, acquired_hosts=acquired,
                evidence={"acquired_hosts": list(acquired),
                          "acquired_at": acquisition_now, "admitted": True})
        except BaseException as exc:
            reason = f"{type(exc).__name__}: {exc}"
            try:
                abort = self._abort_acquisition(acquired, reason)
                self.last_abort_result = abort
            except Exception as cleanup_exc:
                self.last_abort_result = {"released": False, "error":
                                          f"{type(cleanup_exc).__name__}: {cleanup_exc}",
                                          "poller_alive": bool(self.budget.deadman is not None
                                                               and self.budget.deadman.armed)}
            if not (self.last_abort_result or {}).get("release_unconfirmed"):
                self.leased_hosts = [h for h in self.leased_hosts if h not in acquired]
            raise
        self.acquired = True
        event = {"event": "acquired_and_admitted", "hosts": acquired,
                 "acquired_at": acquisition_now,
                 "deadman_started": self.budget.deadman is not None}
        self.events.append(event)
        return {"acquired_at": acquisition_now, "active": active,
                "deadman_started": self.budget.deadman is not None,
                "hosts": acquired, "events": list(self.events)}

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
            if self.pending_abort is not None:
                return self._abort_acquisition(
                    list(self.pending_abort.get("acquired") or []),
                    str(self.pending_abort.get("reason") or "acquisition_failed"))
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
                # are confirmed released; charge up to the hard bound.
                bound = self.budget.mark_release_unconfirmed(self.unit_id, results)
                result = {"released": False, "hosts": dict(results),
                          "poller_alive": poller_alive, "settled": None,
                          "charge_bound": bound,
                          "charge_bound_card_seconds": bound["charge_bound_card_seconds"],
                          "ledger_charged_to_hard_bound_gpu_h": bound["charge_bound_gpu_h"],
                          "S_gpu_h": bound["S_gpu_h"]}
                self.events.append({"event": "release_unconfirmed",
                                    "hosts": dict(results),
                                    "poller_alive": poller_alive,
                                    "charge_bound_card_seconds":
                                        bound["charge_bound_card_seconds"]})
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
