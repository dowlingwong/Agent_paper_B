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

import json
import threading
import time
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import b4f_guards as G
from r1.c3 import b4f_consumers as CS
from r1.c3 import d3c_audit_isolation as AI


class B4FRunnerError(RuntimeError):
    """The §4F unit runner cannot proceed under the launch binding."""


def _atomic_json(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
    tmp.replace(path)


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
                 audit_state_path: str | Path | None = None):
        if not unit_id or not attempt_id or not host or not card:
            raise B4FRunnerError("unit_id, attempt_id, host and card are required")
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
        self.arm_executor = arm_executor
        self.audit_executor = audit_executor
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
        # Call sites: storage and budget guards are constructed before admission.
        self.storage = G.B4FStorageGuard(storage_state_path)
        self.budget = G.B4FBudgetGuard(
            budget_state_path,
            cap_gpu_h=cap_gpu_h,
            deadman_primary_release=release_primary,
            deadman_fallback_release=release_fallback,
            clock=self.clock,
            deadman_poll_interval_s=deadman_poll_interval_s,
        )
        self.admitted = False
        self.terminal: dict[str, Any] | None = None
        self.admission_refusal: dict[str, Any] | None = None
        self.error: str | None = None
        self._stop_event = threading.Event()
        self._stop_reason: str | None = None
        self._monitor_stop = threading.Event()
        self._monitor_thread: threading.Thread | None = None
        self._lock = threading.Lock()

    def _arm_order(self) -> list[str]:
        if self.roster_row is None:
            return ["K", "P", "L", "X"]
        arms = list(self.roster_row.get("arm_order") or [])
        if sorted(arms) != ["K", "L", "P", "X"]:
            raise B4FRunnerError("roster_row.arm_order must be a permutation of K/P/L/X")
        return arms

    def _default_stop_hook(self, unit_id: str, reason: str) -> dict[str, Any]:
        """Controlled release of the active unit through the bound release callbacks."""
        result: dict[str, Any] = {"unit_id": unit_id, "reason": reason, "attempts": []}
        primary_ok = False
        for name, callback in (("primary", self.release_primary), ("fallback", self.release_fallback)):
            if callback is None:
                continue
            try:
                value = callback(unit_id, reason)
                released = not (isinstance(value, Mapping) and value.get("released") is False)
                result["attempts"].append({"channel": name, "released": bool(released),
                                           "result": value})
                if name == "primary":
                    primary_ok = bool(released)
                    if primary_ok:
                        break
            except Exception as exc:
                result["attempts"].append({"channel": name, "released": False,
                                           "error": f"{type(exc).__name__}: {exc}"})
        result["released"] = bool(primary_ok or any(
            a.get("channel") == "fallback" and a.get("released") for a in result["attempts"]))
        return result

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
              projected_gpu_h: float = G.U_MAX_GPU_H,
              copy_host: str | None = None,
              copy_free_bytes: int | None = None,
              copy_free_entries: int | None = None) -> dict[str, Any]:
        """Check storage, admit the budget unit (starts dead-man), then create the root."""
        if self.admitted:
            raise B4FRunnerError("unit already admitted")
        if self.host not in host_free_bytes or self.host not in host_free_entries:
            raise B4FRunnerError("host free bytes/entries for the target host are required")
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
        # Call site 2: budget admission; this starts the independent dead-man timer.
        try:
            active = self.budget.admit(
                self.unit_id, [self.card], self._now(now),
                projected_gpu_h=projected_gpu_h,
                evidence={"attempt_id": self.attempt_id, "host": self.host,
                          "card": self.card,
                          "storage_base": base["event"],
                          "storage_pre_attempt": pre["event"]})
        except G.B4FBudgetStop as exc:
            self.admission_refusal = {"stage": "budget_admission", "reason": str(exc)}
            raise
        self.admitted = True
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
            "storage_base": base, "storage_pre_attempt": pre,
            "budget_active": active,
            "budget_snapshot": self.budget.snapshot(),
            "deadman_started": self.budget.deadman is not None,
            "consumer_roots": {k: str(v) for k, v in consumer_roots.items()},
            "isolation_key": ["admission_unit_id", "campaign_id", "attempt_id"],
        }
        _atomic_json(self.attempt_root / "admission.json", receipt)
        return receipt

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
        arm_fn = arm_executor or self.arm_executor
        audit_fn = audit_executor or self.audit_executor
        if arm_fn is None:
            raise B4FRunnerError("an arm_executor is required (no campaign launch from this draft)")
        error: str | None = None
        complete_arms: list[str] = []
        try:
            for index, arm in enumerate(self.arm_order):
                if self._stop_event.is_set() or self.budget.state["stopped"]:
                    break
                hb = self.heartbeat_once()
                if hb.get("action") == "budget_stop":
                    break
                campaign_id = f"b4f:{arm}:{self.unit_id}"
                arm_fn(campaign_id=campaign_id, arm=arm, index=index,
                       attempt_id=self.attempt_id, consumers=self.consumers)
                complete_arms.append(campaign_id)
            if not self._stop_event.is_set() and not self.budget.state["stopped"] and audit_fn is not None:
                hb = self.heartbeat_once()
                if hb.get("action") != "budget_stop":
                    audit_fn(unit_id=self.unit_id, attempt_id=self.attempt_id,
                             attempt_root=self.attempt_root, consumers=self.consumers)
        except BaseException as exc:  # preserve evidence, settle interrupted, re-raise after
            error = f"{type(exc).__name__}: {exc}"
            self.error = error
        stopped = bool(self._stop_event.is_set() or self.budget.state["stopped"])
        status = "stopped" if stopped else ("interrupted" if error is not None else "complete")
        sample = self._telemetry()
        started = (self.budget.state.get("active") or {}).get("started_at")
        observed = sample.get("observed_card_seconds")
        if observed is None and started is not None:
            observed = max(0.0, float(sample["now"]) - float(started))
        record = self.settle(status=status, actual_card_seconds=observed,
                             evidence={"completed_arms": complete_arms,
                                       "error": error,
                                       "stop_reason": self._stop_reason,
                                       "telemetry": sample})
        record["error"] = error
        record["completed_arms"] = complete_arms
        _atomic_json(self.attempt_root / "terminal.json", record)
        self.terminal = record
        if error is not None:
            raise B4FRunnerError(error)
        return record

    def settle(self, *, status: str = "complete", actual_card_seconds: float | None = None,
               outcome: Any = None,
               evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        # Call site 3: settlement stops the dead-man poller inside the budget guard.
        record = self.budget.settle(
            self.unit_id, actual_card_seconds=actual_card_seconds, status=status,
            outcome=outcome, evidence=evidence)
        self.admitted = False
        self.terminal = record
        if self.attempt_root.exists():
            _atomic_json(self.attempt_root / "terminal.json", record)
        return record

    # ---- enforced refit/audit limits call sites ----
    def admit_refit(self, refit_id: str, now: float | None = None, *,
                    projected_gpu_h: float = 0.0) -> dict[str, Any]:
        return self.refit_guard.admit(refit_id, self._now(now), projected_gpu_h=projected_gpu_h)

    def settle_refit(self, refit_id: str, *, actual_gpu_h: float,
                     status: str = "complete") -> dict[str, Any]:
        return self.refit_guard.settle(refit_id, actual_gpu_h=actual_gpu_h, status=status)

    def admit_audit_unit(self, now: float | None = None) -> dict[str, Any]:
        return self.audit_guard.admit_unit(self.attempt_id, self._now(now))

    def charge_audit_fit(self, *, cpu_seconds: float) -> dict[str, Any]:
        return self.audit_guard.charge_fit(self.attempt_id, cpu_seconds=cpu_seconds)

    def settle_audit_unit(self, *, status: str = "complete") -> dict[str, Any]:
        return self.audit_guard.settle_unit(self.attempt_id, status=status)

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
                "budget": self.budget.snapshot(), "storage": self.storage.snapshot(),
                "deadman": self.budget.deadman.snapshot() if self.budget.deadman is not None else None,
                "terminal": self.terminal}
