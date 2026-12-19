"""D.3c hard 128 GPU-h admission guard and held-card-second watchdog (compute -76 addenda 9-12).

This is a synthetic-testable wrapper boundary outside the cleared production driver. It does
not launch, kill or drive a unit itself: callers pass a ``stop_hook`` that performs the bounded
controlled release/STOP of the current unit (within the 60 s per-host release bound) and records
its evidence. The guard preserves interrupted evidence and never assigns a scientific outcome to
an interrupted unit.

Constants are from the cleared 19 Dec budget record (research main d4f06c705 / a3eec36b7):
stress search 133.74 GPU-h + stress both-held distinct audits 33.864213 GPU-h over 36 starts.
Revision 4 binds U_max explicitly as a per-admission-unit interruption limit, adds an independent
dead-man release with detection latency included in H (2 hosts x (5 s detection + 60 s release)),
keeps uncapped actual consumption alongside the clamped charge, and adds a storage guard covering
retained partial audits and a pre-attempt free-space check for further attempts.
"""
from __future__ import annotations

import json
import math
import os
import shutil
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping, Sequence

from r1.c3 import bc_lease_guard as BG

CAP_GPU_H = 128.0
STARTS_TOTAL = 36
STRESS_SEARCH_GPU_H = 133.74
STRESS_AUDITS_BOTH_HELD_GPU_H = 33.864213
U_MAX_GPU_H = (STRESS_SEARCH_GPU_H + STRESS_AUDITS_BOTH_HELD_GPU_H) / STARTS_TOTAL
CENTRAL_BOTH_HELD_GPU_H = 111.5442
R_GPU_H = U_MAX_GPU_H  # recovery reserve: exactly one worst-case affected/recovery unit
DETECTION_LATENCY_S = 5.0
MAX_POLL_INTERVAL_S = 1.0
RELEASE_AFTER_DETECTION_BOUND_SECONDS = 54.0
# Whole 60 s per-host bound = detection 5 s + at most one poll interval 1 s + release <= 54 s.
RELEASE_BOUND_SECONDS = DETECTION_LATENCY_S + MAX_POLL_INTERVAL_S + RELEASE_AFTER_DETECTION_BOUND_SECONDS  # 60 s total
BOTH_HOSTS = 2
H_GPU_H = BOTH_HOSTS * RELEASE_BOUND_SECONDS / 3600.0
ADMIT_RESERVE_GPU_H = U_MAX_GPU_H + R_GPU_H + H_GPU_H
UNIT_DEADLINE_CARD_SECONDS = U_MAX_GPU_H * 3600.0
RELEASE_RESERVE_CARD_SECONDS = H_GPU_H * 3600.0
# Addendum 15 item 3: callback-independent host-side hard limit on each TASL host.
# U_max is the held-card bound for both cards; the per-host wall limit is
# (U_max x 3600) / 2 hosts + the 60 s per-host reserve, and the hard charge bound
# is min(U_max + H (both hosts), the sum of both host-side limits) = 16880.4213 card-seconds.
HOST_HARD_LIMIT_RESERVE_S = 60.0
HOST_HARD_LIMIT_S = UNIT_DEADLINE_CARD_SECONDS / BOTH_HOSTS + HOST_HARD_LIMIT_RESERVE_S
HARD_CHARGE_BOUND_CARD_SECONDS = min(UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS,
                                     BOTH_HOSTS * HOST_HARD_LIMIT_S)
HARD_CHARGE_BOUND_GPU_H = HARD_CHARGE_BOUND_CARD_SECONDS / 3600.0
TELEMETRY_MAX_GAP_S = 30.0
FUTURE_SKEW_TOLERANCE_S = 2.0
PER_UNIT_INTERRUPTION_LIMIT_GPU_H = U_MAX_GPU_H
# Task-specific central both-held projections from D3C_144_CAMPAIGN_PROJECTION_20261215.md:
# 16.21 CIFAR + 20.54 FMNIST + 40.93 Breakout over 12 admission units (starts) per task.
TASK_SEARCH_CENTRAL_GPU_H = {
    "mlab_cifar10": 16.21, "mlgym_fmnist": 20.54, "mlgym_breakout_minatar": 40.93,
}
TASK_ADMISSION_UNITS = {"mlab_cifar10": 12, "mlgym_fmnist": 12, "mlgym_breakout_minatar": 12}
TASK_CENTRAL_UNIT_GPU_H = {
    task: TASK_SEARCH_CENTRAL_GPU_H[task] / TASK_ADMISSION_UNITS[task]
    + STRESS_AUDITS_BOTH_HELD_GPU_H / STARTS_TOTAL
    for task in TASK_SEARCH_CENTRAL_GPU_H
}
# The stress case (all campaigns at Breakout worker time and the full 80-call cap) is the
# task-independent upper bound for any task; each task's central unit is below that bound.
TASK_UPPER_BOUND_GPU_H = {task: U_MAX_GPU_H for task in TASK_SEARCH_CENTRAL_GPU_H}
# Storage projection including retained partial audits: search 25 MiB + terminal audits 25 MiB
# + up to 2 retained failed attempts x (25 MiB attempt + 25 MiB retained partial audit).
MIB = 1024 * 1024
GIB = 1024 * 1024 * 1024
SEARCH_PER_CAMPAIGN_BYTES = 25 * MIB
TERMINAL_AUDITS_PER_CAMPAIGN_BYTES = 25 * MIB
RETAINED_FAILED_ATTEMPTS_BASE = 2
RETAINED_ATTEMPT_SEARCH_BYTES = 25 * MIB
RETAINED_PARTIAL_AUDIT_BYTES = 25 * MIB
ATTEMPT_WORST_CASE_BYTES = RETAINED_ATTEMPT_SEARCH_BYTES + RETAINED_PARTIAL_AUDIT_BYTES
PER_CAMPAIGN_BASE_BYTES = (
    SEARCH_PER_CAMPAIGN_BYTES + TERMINAL_AUDITS_PER_CAMPAIGN_BYTES
    + RETAINED_FAILED_ATTEMPTS_BASE * ATTEMPT_WORST_CASE_BYTES
)
CAMPAIGNS_TOTAL = 144
TOTAL_OUTPUT_TREE_BYTES = CAMPAIGNS_TOTAL * PER_CAMPAIGN_BASE_BYTES
HOST_MARGIN_BYTES = 5 * GIB
HOST_REQUIRED_EACH_BYTES = 2 * TOTAL_OUTPUT_TREE_BYTES + HOST_MARGIN_BYTES
SCHEMA = "d3c_budget_guard/v1"
STORAGE_SCHEMA = "d3c_storage_guard/v1"
FORBIDDEN_OUTCOME_KEYS = frozenset({
    "outcome", "scientific_outcome", "gain", "metric", "score", "kept", "delta_label",
    "audit_value", "audit_result", "result",
})


class BudgetStop(RuntimeError):
    """A safe budget STOP: no further unit may be admitted."""


def utc(epoch: float) -> str:
    return datetime.fromtimestamp(float(epoch), tz=timezone.utc).isoformat(timespec="seconds")


def _now_iso() -> str:
    return datetime.now(tz=timezone.utc).isoformat(timespec="seconds")


def _as_finite_float(value: Any) -> float | None:
    """Return a finite float or None; non-finite/unparsable values are untrusted telemetry."""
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


HOST_HARD_LIMIT_IMPLEMENTATIONS = frozenset({"systemd-run", "reaper"})
HOST_HARD_LIMIT_CONFIG_KEYS = frozenset({"implementation", "seconds_per_host"})
HOST_HARD_LIMIT_REAPER = Path(__file__).with_name("host_hard_limit_reaper.py")
HOST_HARD_LIMIT_LAUNCHERS = frozenset({"timeout", "systemd-run"})


def default_host_hard_limit_implementation() -> str:
    """Prefer the user systemd cgroup scope; fall back to the tag reaper."""
    return "systemd-run" if shutil.which("systemd-run") else "reaper"


def host_hard_limit_argv(argv, *, implementation: str | None = None):
    """Wrap the GPU process in a host-side limit independent of our callbacks.

    ``systemd-run --user --scope -p RuntimeMaxSec=...`` puts the driver in a
    transient user scope that ends every process left in it, including
    processes started in a new session.  ``reaper`` is the fallback when no
    user systemd manager is available (and also covers descendants that move to
    a sibling cgroup): it tags the whole process tree and kills every process
    carrying the tag at the deadline.  The wall limit is U_max/BOTH_HOSTS + 60 s
    reserve per host (both hosts together U_max + H = 16880.4213 card-seconds).
    """
    argv = [str(x) for x in argv]
    if not argv:
        raise ValueError("a non-empty GPU command is required")
    if implementation is None:
        implementation = default_host_hard_limit_implementation()
    if implementation == "systemd-run":
        return ["systemd-run", "--user", "--scope", "-p",
                f"RuntimeMaxSec={HOST_HARD_LIMIT_S:.3f}", "--", *argv]
    if implementation == "reaper":
        return [sys.executable, str(HOST_HARD_LIMIT_REAPER),
                "--seconds", f"{HOST_HARD_LIMIT_S:.3f}", "--", *argv]
    raise ValueError(f"unknown host hard-limit implementation {implementation!r}")


def _env_launcher_index(argv: Sequence[str]) -> int | None:
    """Return the index of the first command token after an optional env prefix."""
    index = 0
    while index < len(argv):
        token = str(argv[index])
        base = os.path.basename(token)
        if base != "env":
            return index
        index += 1
        while index < len(argv):
            candidate = str(argv[index])
            if candidate == "--":
                index += 1
                break
            if candidate in {"-u", "--unset", "-C", "--chdir", "-S", "--split-string",
                             "--argv0", "--default-signal", "--ignore-signal"}:
                index += 2
                continue
            if candidate.startswith("-"):
                index += 1
                continue
            if "=" in candidate:
                index += 1
                continue
            break
    return None


def is_prewrapped_host_limit_argv(argv: Sequence[str]) -> bool:
    """True if a command already starts with a host-limit launcher.

    Covers bare names, absolute/relative paths (``/usr/bin/timeout``) and
    ``env``-prefixed forms (``env timeout ...``, ``/usr/bin/env A=1 systemd-run``).
    """
    if not isinstance(argv, Sequence) or isinstance(argv, (str, bytes)) or not argv:
        return False
    index = _env_launcher_index(argv)
    if index is None or index >= len(argv):
        return False
    return os.path.basename(str(argv[index])) in HOST_HARD_LIMIT_LAUNCHERS


def validate_host_hard_limit_config(config: Any) -> dict[str, Any]:
    """Require an explicit host-side hard-limit binding before launching GPU work."""
    if not isinstance(config, Mapping) or set(config) != HOST_HARD_LIMIT_CONFIG_KEYS:
        raise ValueError(
            "host_hard_limit must declare exactly implementation and seconds_per_host")
    implementation = config.get("implementation")
    if implementation not in HOST_HARD_LIMIT_IMPLEMENTATIONS:
        raise ValueError(
            f"host_hard_limit implementation must be one of {sorted(HOST_HARD_LIMIT_IMPLEMENTATIONS)}")
    seconds = _as_finite_float(config.get("seconds_per_host"))
    if seconds is None or abs(seconds - HOST_HARD_LIMIT_S) > 1e-6:
        raise ValueError(
            f"host_hard_limit seconds_per_host must equal {HOST_HARD_LIMIT_S:.5f}")
    return {"implementation": implementation, "seconds_per_host": HOST_HARD_LIMIT_S}


# The release/dead-man implementation lives in the canonical
# ``r1.c3.bc_lease_guard`` module.  This adapter supplies the D.3c release-bound
# convention (detection + poll + release-bound <= 60 s).
class DeadmanLeaseRelease(BG.DeadmanLeaseRelease):
    """D.3c adapter over the canonical ``bc_lease_guard.DeadmanLeaseRelease``."""

    def __init__(self, unit_id: str, hosts: list[str], *,
                 primary_release: Callable[[str, str], Any],
                 fallback_release: Callable[[str, str], Any] | None = None,
                 detection_latency_s: float = DETECTION_LATENCY_S,
                 release_bound_s: float = RELEASE_AFTER_DETECTION_BOUND_SECONDS,
                 poll_interval_s: float = MAX_POLL_INTERVAL_S,
                 clock: Callable[[], float] = time.monotonic,
                 before_release: Callable[[str, str], Any] | None = None):
        super().__init__(
            unit_id, hosts,
            primary_release=primary_release,
            fallback_release=fallback_release,
            detection_latency_s=detection_latency_s,
            release_bound_s=release_bound_s,
            poll_interval_s=poll_interval_s,
            total_bound_s=60.0,
            bound_includes_poll=False,
            include_poll_in_worst_case=True,
            clock=clock,
            schema="d3c_independent_deadman_release/v1",
            before_release=before_release,
        )


class D3CStorageGuard:
    """Storage projection and pre-attempt free-space check with retained partial audits."""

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
            "search_per_campaign_bytes": SEARCH_PER_CAMPAIGN_BYTES,
            "terminal_audits_per_campaign_bytes": TERMINAL_AUDITS_PER_CAMPAIGN_BYTES,
            "retained_failed_attempts_base": RETAINED_FAILED_ATTEMPTS_BASE,
            "retained_attempt_search_bytes": RETAINED_ATTEMPT_SEARCH_BYTES,
            "retained_partial_audit_bytes_per_attempt": RETAINED_PARTIAL_AUDIT_BYTES,
            "attempt_worst_case_bytes": ATTEMPT_WORST_CASE_BYTES,
            "per_campaign_base_bytes": PER_CAMPAIGN_BASE_BYTES,
            "per_campaign_base_MiB": PER_CAMPAIGN_BASE_BYTES / MIB,
            "campaigns_total": CAMPAIGNS_TOTAL,
            "total_output_tree_bytes": TOTAL_OUTPUT_TREE_BYTES,
            "total_output_tree_GiB": TOTAL_OUTPUT_TREE_BYTES / GIB,
            "host_margin_bytes": HOST_MARGIN_BYTES,
            "host_required_each_bytes": HOST_REQUIRED_EACH_BYTES,
            "host_required_each_GiB": HOST_REQUIRED_EACH_BYTES / GIB,
            "host_rule": "each host >= 2 x total_output_tree + 5 GiB free at admission and every unit boundary",
            "further_attempt_rule": "before each further attempt refuse unless free_bytes >= retained_bytes + attempt_worst_case_bytes + host_margin_bytes and record the check",
        }

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def base_admission_check(self, unit_id: str, host_free_bytes: Mapping[str, int]) -> dict[str, Any]:
        required = HOST_REQUIRED_EACH_BYTES
        allow = bool(host_free_bytes) and all(int(v) >= required for v in host_free_bytes.values())
        event = {"at": _now_iso(), "event": "base_admission_space_check", "unit_id": unit_id,
                 "host_free_bytes": {str(k): int(v) for k, v in host_free_bytes.items()},
                 "required_free_bytes": required, "allow": allow}
        self.state["events"].append(event)
        if not allow:
            self.state["stopped"] = True
            self.state["stop_reason"] = "storage_stop_base_admission_space"
        self._save()
        return {"allow": allow, "required_free_bytes": required, "event": event}

    def pre_attempt_check(self, attempt_id: str, *, host: str, free_bytes: int,
                          retained_bytes: int, further_attempt: bool = True) -> dict[str, Any]:
        retained = max(0, int(retained_bytes))
        free = int(free_bytes)
        required = retained + ATTEMPT_WORST_CASE_BYTES + HOST_MARGIN_BYTES
        allow = free >= required
        event = {"at": _now_iso(), "event": "pre_attempt_space_check", "attempt_id": str(attempt_id),
                 "host": str(host), "further_attempt": bool(further_attempt),
                 "free_bytes": free, "retained_bytes": retained,
                 "attempt_worst_case_bytes": ATTEMPT_WORST_CASE_BYTES,
                 "host_margin_bytes": HOST_MARGIN_BYTES, "required_free_bytes": required,
                 "allow": allow}
        self.state["events"].append(event)
        if not allow:
            self.state["stopped"] = True
            self.state["stop_reason"] = "storage_stop_pre_attempt_space"
        self._save()
        return {"allow": allow, "required_free_bytes": required, "event": event}

    def snapshot(self) -> dict[str, Any]:
        return {"projection": self.projection(), "stopped": self.state["stopped"],
                "stop_reason": self.state["stop_reason"], "events": list(self.state["events"])}


class D3CBudgetGuard:
    """Refuse admission unless B = CAP - S - Q >= U_max + R + H; watch held card-seconds."""

    def __init__(self, state_path: str | Path | None = None, *, cap_gpu_h: float = CAP_GPU_H,
                 deadman_primary_release: Callable[[str, str], Any] | None = None,
                 deadman_fallback_release: Callable[[str, str], Any] | None = None,
                 clock: Callable[[], float] | None = None,
                 deadman_poll_interval_s: float = MAX_POLL_INTERVAL_S,
                 require_reconciled_ledger: bool = False,
                 require_external_sources: bool = False):
        self.state_path = Path(state_path) if state_path else None
        self.cap_gpu_h = float(cap_gpu_h)
        self.deadman_primary_release = deadman_primary_release
        self.deadman_fallback_release = deadman_fallback_release
        # The guard's ``now`` arguments and the independent dead-man timer share this clock
        # domain.  admit() aligns the timer's origin to the caller's first ``now`` value, so
        # synthetic clocks and epoch/monotonic conventions cannot silence or pre-fire it.
        self.clock = clock or time.monotonic
        self.deadman_poll_interval_s = float(deadman_poll_interval_s)
        if self.deadman_poll_interval_s < 0 or self.deadman_poll_interval_s > MAX_POLL_INTERVAL_S + 1e-9:
            raise ValueError("deadman_poll_interval_s must be <= 1.0 s to keep the 60 s per-host bound")
        self.require_reconciled_ledger = bool(require_reconciled_ledger)
        self.require_external_sources = bool(require_external_sources)
        self._reconciled_this_process = False
        self.deadman: DeadmanLeaseRelease | None = None
        self.state: dict[str, Any] = {
            "schema": SCHEMA,
            "cap_gpu_h": self.cap_gpu_h,
            "spent_card_seconds": 0.0,
            "actual_spent_card_seconds": 0.0,
            "reconciled_actual_card_seconds": 0.0,
            "ledger_reconciled": not self.require_reconciled_ledger,
            "ledger_reconciliation": None,
            "require_reconciled_ledger": self.require_reconciled_ledger,
            "require_external_sources": self.require_external_sources,
            "uncertain_card_seconds": 0.0,
            "unconfirmed_charge_card_seconds": 0.0,
            "outstanding_reserved_gpu_h": 0.0,
            "stopped": False,
            "stop_reason": None,
            "active": None,
            "units": [],
            "events": [],
            "constants": {
                "U_max_gpu_h": U_MAX_GPU_H,
                "R_gpu_h": R_GPU_H,
                "H_gpu_h": H_GPU_H,
                "admit_reserve_gpu_h": ADMIT_RESERVE_GPU_H,
                "unit_deadline_card_seconds": UNIT_DEADLINE_CARD_SECONDS,
                "release_reserve_card_seconds": RELEASE_RESERVE_CARD_SECONDS,
                "release_bound_seconds_per_host": RELEASE_BOUND_SECONDS,
                "detection_latency_s": DETECTION_LATENCY_S,
                "max_poll_interval_s": MAX_POLL_INTERVAL_S,
                "release_after_detection_bound_s": RELEASE_AFTER_DETECTION_BOUND_SECONDS,
                "both_hosts": BOTH_HOSTS,
                "host_hard_limit_s_per_host": HOST_HARD_LIMIT_S,
                "host_hard_limit_reserve_s": HOST_HARD_LIMIT_RESERVE_S,
                "hard_charge_bound_card_seconds": HARD_CHARGE_BOUND_CARD_SECONDS,
                "hard_charge_bound_gpu_h": HARD_CHARGE_BOUND_GPU_H,
                "admission_predicate": "projected <= U_max and B = 128 - S - Q >= 9.3446785 GPU-h; S cumulative actual uncapped spend across all attempt directories from the reconciled ledger; Q worst-case remainder of outstanding units",
            },
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != SCHEMA:
                raise ValueError("budget state schema differs")
            loaded.setdefault("reconciled_actual_card_seconds", 0.0)
            loaded.setdefault("ledger_reconciled", not self.require_reconciled_ledger)
            loaded.setdefault("ledger_reconciliation", None)
            loaded.setdefault("require_reconciled_ledger", self.require_reconciled_ledger)
            loaded["require_reconciled_ledger"] = self.require_reconciled_ledger
            loaded.setdefault("require_external_sources", self.require_external_sources)
            loaded["require_external_sources"] = self.require_external_sources
            loaded.setdefault("unconfirmed_charge_card_seconds", 0.0)
            if self.require_reconciled_ledger:
                # A persisted flag from an earlier process is stale: require a
                # fresh successful reconciliation before any admission.
                loaded["ledger_reconciled"] = False
            self.state = loaded

    @property
    def spent_gpu_h(self) -> float:
        return self.state["spent_card_seconds"] / 3600.0

    @property
    def actual_spent_gpu_h(self) -> float:
        """Uncapped actual consumption in the cost ledger, alongside the clamped charge."""
        return float(self.state.get("actual_spent_card_seconds", 0.0)) / 3600.0

    @property
    def balance_gpu_h(self) -> float:
        """Clamped charged balance (historical reporting field)."""
        return self.cap_gpu_h - self.spent_gpu_h - float(self.state["outstanding_reserved_gpu_h"])

    @property
    def accounting_spend_gpu_h(self) -> float:
        """S = cumulative uncapped actual spend across attempts (reconciled ledger included)."""
        reconciled = float(self.state.get("reconciled_actual_card_seconds", 0.0)) / 3600.0
        unconfirmed = float(self.state.get("unconfirmed_charge_card_seconds", 0.0)) / 3600.0
        return max(self.spent_gpu_h, self.actual_spent_gpu_h, reconciled, unconfirmed)

    @property
    def admission_balance_gpu_h(self) -> float:
        """B = 128 - S - Q with S the cumulative actual uncapped spend."""
        return self.cap_gpu_h - self.accounting_spend_gpu_h - float(self.state["outstanding_reserved_gpu_h"])

    def _event(self, kind: str, **fields: Any) -> None:
        self.state["events"].append({"at": _now_iso(), "event": kind, **fields})
        self._save()

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def reconcile_ledger(self, attempt_entries: Sequence[Mapping[str, Any]], *,
                         scheduler_actual_gpu_h: float | None = None,
                         lease_actual_gpu_h: float | None = None,
                         error: str | None = None, tolerance_gpu_h: float = 1e-6) -> dict[str, Any]:
        """Reconcile S from all attempt directories against lease and scheduler records.

        When external records are supplied they must both be finite, non-negative
        and agree with the durable ledger total (and with each other).  The
        reconciliation is fresh and single-use: one admission consumes it.
        """
        entries = list(attempt_entries or [])
        # A fresh stage has an empty ledger.  With require_reconciled_ledger it
        # may reconcile only when both external lease and scheduler records are
        # supplied and verified at zero below; empty with no external records
        # stays refused (allow_empty remains false).
        external_records_supplied = (scheduler_actual_gpu_h is not None
                                     and lease_actual_gpu_h is not None)
        allow_empty = (not self.require_reconciled_ledger
                       or (not entries and external_records_supplied))
        result = BG.reconcile_ledger_entries(
            entries, allow_empty=allow_empty, allow_charged_fallback=False,
            scheduler_actual_gpu_h=scheduler_actual_gpu_h,
            error=error, tolerance_gpu_h=tolerance_gpu_h)
        total_gpu_h = result["reconciled_actual_gpu_h"]
        reason = None if result["reconciled"] else result["reason"]
        if reason is None:
            provided = scheduler_actual_gpu_h is not None or lease_actual_gpu_h is not None
            if self.require_external_sources and (scheduler_actual_gpu_h is None or lease_actual_gpu_h is None):
                reason = "external_lease_and_scheduler_records_required"
            elif provided and (scheduler_actual_gpu_h is None or lease_actual_gpu_h is None):
                reason = "external_lease_and_scheduler_records_required"
            if reason is None and lease_actual_gpu_h is not None:
                lease = _as_finite_float(lease_actual_gpu_h)
                if lease is None or lease < 0.0:
                    reason = "invalid_lease_record"
                elif abs(lease - total_gpu_h) > tolerance_gpu_h:
                    reason = "ledger_disagrees_with_lease_record"
            if reason is None and scheduler_actual_gpu_h is not None and lease_actual_gpu_h is not None:
                sched = _as_finite_float(scheduler_actual_gpu_h)
                lease = _as_finite_float(lease_actual_gpu_h)
                if sched is None or lease is None or abs(sched - lease) > tolerance_gpu_h:
                    reason = "scheduler_and_lease_records_disagree"
        external_verified = bool(reason is None and scheduler_actual_gpu_h is not None
                                 and lease_actual_gpu_h is not None)
        if reason is not None:
            self._reconciled_this_process = False
            self.state["ledger_reconciled"] = False
            self.state["ledger_reconciliation"] = {
                "at": _now_iso(), "reconciled": False, "reason": reason,
                "attempts": len(entries), "reconciled_actual_gpu_h": total_gpu_h,
                "scheduler_actual_gpu_h": scheduler_actual_gpu_h,
                "lease_actual_gpu_h": lease_actual_gpu_h,
                "external_sources_verified": False}
            self._event("ledger_unreconciled", reason=reason, attempts=len(entries),
                        reconciled_actual_gpu_h=total_gpu_h)
            return {"reconciled": False, "reason": reason,
                    "reconciled_actual_gpu_h": total_gpu_h}
        self.state["ledger_reconciled"] = True
        self._reconciled_this_process = True
        self.state["reconciled_actual_card_seconds"] = result["total_card_seconds"]
        self.state["ledger_reconciliation"] = {
            "at": _now_iso(), "reconciled": True, "attempts": len(entries),
            "reconciled_actual_gpu_h": total_gpu_h,
            "scheduler_actual_gpu_h": scheduler_actual_gpu_h,
            "lease_actual_gpu_h": lease_actual_gpu_h,
            "external_sources_verified": external_verified}
        self._event("ledger_reconciled", attempts=len(entries),
                    reconciled_actual_gpu_h=total_gpu_h,
                    scheduler_actual_gpu_h=scheduler_actual_gpu_h,
                    lease_actual_gpu_h=lease_actual_gpu_h,
                    external_sources_verified=external_verified,
                    S_gpu_h=self.accounting_spend_gpu_h,
                    B_gpu_h=self.admission_balance_gpu_h)
        return {"reconciled": True, "attempts": len(entries),
                "reconciled_actual_gpu_h": total_gpu_h,
                "external_sources_verified": external_verified}

    def reconcile_attempt_directories(self, roots, *, exclude_paths=(),
                                      scheduler_actual_gpu_h: float | None = None,
                                      lease_actual_gpu_h: float | None = None) -> dict[str, Any]:
        """Scan terminal attempt directories and reconcile against lease and scheduler records."""
        scanned = BG.scan_attempt_directories(
            roots, exclude_paths=exclude_paths, allow_empty=True,
            allow_charged_fallback=False, require_terminal_status=True)
        if not scanned["reconciled"]:
            err = str(scanned.get("reason") or "scan_error")
            if err.startswith("ledger_error: "):
                err = err[len("ledger_error: "):]
            return self.reconcile_ledger([], error=err,
                                         scheduler_actual_gpu_h=scheduler_actual_gpu_h,
                                         lease_actual_gpu_h=lease_actual_gpu_h)
        entries = list(scanned.get("entries") or [])
        return self.reconcile_ledger(entries, scheduler_actual_gpu_h=scheduler_actual_gpu_h,
                                     lease_actual_gpu_h=lease_actual_gpu_h)

    def can_admit(self, projected_gpu_h: float = U_MAX_GPU_H) -> dict[str, Any]:
        recon = self.state.get("ledger_reconciliation") or {}
        detail = recon.get("reason")
        external_ok = (not self.require_external_sources
                       or bool(recon.get("external_sources_verified") is True))
        if not external_ok and detail is None:
            detail = "external_lease_and_scheduler_records_required"
        return BG.admission_decision(
            projected_gpu_h=projected_gpu_h, u_max_gpu_h=U_MAX_GPU_H,
            balance_gpu_h=self.admission_balance_gpu_h,
            reserve_gpu_h=ADMIT_RESERVE_GPU_H,
            stopped=bool(self.state["stopped"]),
            stop_reason=self.state.get("stop_reason"),
            ledger_reconciled=(
                bool(self.state.get("ledger_reconciled",
                                    not self.require_reconciled_ledger))
                and (not self.require_reconciled_ledger
                     or self._reconciled_this_process)
                and external_ok),
            ledger_detail=detail,
            primary_release_present=self.deadman_primary_release is not None,
            fallback_release_present=self.deadman_fallback_release is not None,
            projected_reason="projected_cost_exceeds_U_max",
            insufficient_reason="insufficient_balance_for_U_max_R_H",
            extra={"S_gpu_h": self.accounting_spend_gpu_h,
                   "Q_gpu_h": float(self.state["outstanding_reserved_gpu_h"])})

    def persist_stop_before_release(self, unit_id: str, reason: str, *,
                                    stop_reason: str | None = None,
                                    extra: Mapping[str, Any] | None = None,
                                    mark_deadline: bool = True) -> dict[str, Any]:
        """Persist the STOP durably before any release callback is invoked."""
        self.state["stopped"] = True
        self.state["stop_reason"] = stop_reason or ("budget_stop_" + str(reason))
        active = self.state.get("active")
        if active is not None and str(active.get("unit_id")) == str(unit_id):
            if mark_deadline:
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

    def _raise_if_refused(self, unit_id: str, decision: Mapping[str, Any]) -> None:
        if decision["admit"]:
            return
        if not self.state["stopped"] and decision["reason"] == "insufficient_balance_for_U_max_R_H":
            self.state["stopped"] = True
            self.state["stop_reason"] = "budget_stop_before_admission"
            self._event("budget_stop_before_admission", balance_gpu_h=self.balance_gpu_h,
                        required_gpu_h=ADMIT_RESERVE_GPU_H, candidate_unit=unit_id)
        raise BudgetStop(f"cannot admit {unit_id}: {decision['reason']}")

    def begin_acquisition(self, unit_id: str, held_cards: list[str], now: float, *,
                          projected_gpu_h: float = U_MAX_GPU_H,
                          evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Start accounting and the independent dead-man at first host acquisition.

        Called before the first host lease is acquired so a stalled second
        acquisition or a failed admit is already covered by the running
        dead-man timer, the active reservation Q and the hard charge bound.
        """
        decision = self.can_admit(projected_gpu_h)
        self._raise_if_refused(unit_id, decision)
        if self.state["active"] is not None:
            raise BudgetStop("another unit is active")
        if not unit_id or not held_cards:
            raise ValueError("unit_id and held_cards are required")
        active = {
            "unit_id": str(unit_id), "held_cards": list(held_cards), "started_at": float(now),
            "acquired_at": None, "acquired_hosts": [], "acquiring": True,
            "last_telemetry_at": None, "observed_card_seconds": 0.0, "uncertain": False,
            "evidence": dict(evidence or {}), "deadline_triggered": False, "stop_hook_called": False,
            "admission_balance_before_gpu_h": decision["balance_gpu_h"],
        }
        self.state["active"] = active
        self.state["outstanding_reserved_gpu_h"] = U_MAX_GPU_H
        self._reconciled_this_process = False
        if (self.deadman_primary_release is None
                or self.deadman_fallback_release is None):
            self.state["active"] = None
            self.state["outstanding_reserved_gpu_h"] = 0.0
            raise BudgetStop("cannot admit: deadman_release_callbacks_missing")
        now_float = float(now)
        clock_offset = self.clock() - now_float

        def deadman_clock(offset: float = clock_offset) -> float:
            return self.clock() - offset

        def before_release(uid: str, reason: str) -> Any:
            return self.persist_stop_before_release(
                uid, reason,
                stop_reason="budget_stop_independent_deadman_release")

        self.deadman = DeadmanLeaseRelease(
            unit_id, list(held_cards),
            primary_release=self.deadman_primary_release,
            fallback_release=self.deadman_fallback_release,
            poll_interval_s=self.deadman_poll_interval_s,
            clock=deadman_clock, before_release=before_release)
        self.deadman.arm(now_float)
        # The independent poller runs from first acquisition until confirmed release/settle.
        self.deadman.start()
        self._event("acquisition_started", unit_id=unit_id,
                    balance_before_gpu_h=decision["balance_gpu_h"],
                    reserved_gpu_h=U_MAX_GPU_H, held_cards=list(held_cards),
                    deadman_started=True, host_hard_limit_s=HOST_HARD_LIMIT_S,
                    hard_charge_bound_card_seconds=HARD_CHARGE_BOUND_CARD_SECONDS)
        return dict(active)

    def note_host_acquired(self, unit_id: str, host: str, now: float | None = None) -> dict[str, Any]:
        active = self.state.get("active")
        if active is None or str(active.get("unit_id")) != str(unit_id):
            raise BudgetStop("no active acquisition for this unit")
        active.setdefault("acquired_hosts", []).append(str(host))
        if active.get("acquired_at") is None:
            active["acquired_at"] = self.clock() if now is None else float(now)
        self._event("host_acquired", unit_id=unit_id, host=str(host),
                    acquired_hosts=list(active["acquired_hosts"]))
        return dict(active)

    def complete_acquisition(self, unit_id: str, *, acquired_hosts: list[str] | None = None,
                             evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        active = self.state.get("active")
        if active is None or str(active.get("unit_id")) != str(unit_id):
            raise BudgetStop("no active acquisition for this unit")
        active["acquiring"] = False
        if acquired_hosts is not None:
            active["acquired_hosts"] = list(acquired_hosts)
        if evidence:
            active["evidence"] = {**dict(active.get("evidence") or {}), **dict(evidence)}
        self._event("admitted", unit_id=unit_id,
                    balance_before_gpu_h=active.get("admission_balance_before_gpu_h"),
                    reserved_gpu_h=U_MAX_GPU_H, held_cards=list(active["held_cards"]),
                    acquired_hosts=list(active.get("acquired_hosts") or []),
                    deadman_started=bool(self.deadman is not None))
        return dict(active)

    def admit(self, unit_id: str, held_cards: list[str], now: float, *,
              projected_gpu_h: float = U_MAX_GPU_H,
              evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        self.begin_acquisition(unit_id, held_cards, now, projected_gpu_h=projected_gpu_h,
                               evidence=evidence)
        return self.complete_acquisition(unit_id, acquired_hosts=list(held_cards),
                                         evidence=evidence)

    def mark_release_unconfirmed(self, unit_id: str, release_result: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Charge the active unit to the callback-independent hard bound until release confirms."""
        bound = float(HARD_CHARGE_BOUND_CARD_SECONDS)
        active = self.state.get("active")
        if active is not None and str(active.get("unit_id")) == str(unit_id):
            active["release_unconfirmed"] = True
            active["charge_bound_card_seconds"] = bound
            active["host_hard_limit_s"] = HOST_HARD_LIMIT_S
        self.state["unconfirmed_charge_card_seconds"] = max(
            float(self.state.get("unconfirmed_charge_card_seconds", 0.0)), bound)
        self._event("release_unconfirmed_charge_bound", unit_id=unit_id,
                    charge_bound_card_seconds=bound,
                    charge_bound_gpu_h=bound / 3600.0,
                    host_hard_limit_s=HOST_HARD_LIMIT_S,
                    callback_independent=True,
                    S_gpu_h=self.accounting_spend_gpu_h,
                    release_result=dict(release_result or {}))
        return {"unit_id": unit_id, "charge_bound_card_seconds": bound,
                "charge_bound_gpu_h": bound / 3600.0,
                "host_hard_limit_s": HOST_HARD_LIMIT_S,
                "callback_independent": True,
                "S_gpu_h": self.accounting_spend_gpu_h}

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
        """Return max(observed, conservative) card-seconds; stale/missing telemetry counts as spent.

        Non-finite, overflowing or backward/future telemetry is untrusted: it is flagged as
        invalid and triggers a safe STOP rather than delaying the hard deadline.
        """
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
                # Untrusted earlier telemetry: count full elapsed wall time conservatively.
                conservative = held_card_wall
            elif last is None:
                conservative = held_card_wall
                uncertain = True
            else:
                last_val = _as_finite_float(last)
                if last_val is not None and last_val > now_val and \
                        last_val - now_val <= FUTURE_SKEW_TOLERANCE_S:
                    # addendum 11: a bounded future skew is benign; clamp to now.
                    active["last_telemetry_skew_clamped_s"] = last_val - now_val
                    last_val = now_val
                    active["last_telemetry_at"] = now_val
                if last_val is None or last_val < started or last_val > now_val:
                    # Future beyond tolerance/backward telemetry must not suppress the hard deadline.
                    invalid = True
                    active["telemetry_invalid"] = True
                    conservative = held_card_wall
                    uncertain = True
                else:
                    gap = max(0.0, now_val - last_val)
                    if gap > TELEMETRY_MAX_GAP_S:
                        uncertain = True
                    # The held cards have been charged card-seconds since started_at.  A fresh
                    # or stale telemetry counter below cards * (telemetry time - started_at)
                    # undercounts held card-seconds; floor by held wall time and treat it as
                    # untrusted telemetry so it cannot pass the per-unit cap or yield an outcome.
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
        """Hard-deadline watchdog on held card-seconds. Calls controlled stop_hook, never os.kill."""
        active = self.state["active"]
        if active is None:
            return {"action": "none", "reason": "no_active_unit"}
        if self.deadman is not None:
            self.deadman.heartbeat(now)
        counted = self.counted_card_seconds(now, observed_card_seconds=observed_card_seconds,
                                            last_telemetry_at=last_telemetry_at)
        card_seconds = counted["card_seconds"]
        result = {"action": "continue", "card_seconds": card_seconds, "uncertain": counted["uncertain"],
                  "deadline_card_seconds": UNIT_DEADLINE_CARD_SECONDS,
                  "remaining_after_count_gpu_h": self.cap_gpu_h - (self.spent_gpu_h + card_seconds / 3600.0)}
        if counted["uncertain"]:
            self.state["uncertain_card_seconds"] = max(self.state["uncertain_card_seconds"], card_seconds)
        trigger = card_seconds + 1e-9 >= UNIT_DEADLINE_CARD_SECONDS or bool(counted.get("invalid_telemetry"))
        # Even if a caller reports impossible extra spend, stop before exhausting R + H.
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
            # Persist the STOP before invoking the release hook, so a hook failure cannot
            # resurrect admission on reload.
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

    def settle(self, unit_id: str, *, actual_card_seconds: float | None = None, status: str = "complete",
               outcome: Any = None, evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        active = self.state["active"]
        if active is None or active["unit_id"] != unit_id:
            raise ValueError("unit is not active")
        actual = _as_finite_float(actual_card_seconds) if actual_card_seconds is not None else None
        base_uncertain = (bool(active.get("deadline_triggered")) or bool(active.get("uncertain"))
                          or bool(active.get("release_unconfirmed"))
                          or actual is None or actual < 0.0)
        if base_uncertain:
            # Uncertain or unconfirmed consumption charges the callback-independent hard bound.
            charged = max(float(active["observed_card_seconds"]),
                          HARD_CHARGE_BOUND_CARD_SECONDS)
        else:
            charged = actual
        if not math.isfinite(charged) or charged < 0.0:
            charged = HARD_CHARGE_BOUND_CARD_SECONDS
            base_uncertain = True
        # Cap is hard: charge at most the remaining allowance; record any overrun attempt separately.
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
            "scientific_outcome_assigned": bool(not stopped_or_interrupted and status not in {"interrupted", "stopped"} and outcome is not None),
            "outcome": None if stopped_or_interrupted else (outcome if status not in {"interrupted", "stopped"} else None),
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
        self.state["unconfirmed_charge_card_seconds"] = 0.0
        self.state["active"] = None
        if self.deadman is not None:
            self.deadman.stop()
        record["actual_card_seconds"] = requested_card_seconds
        record["actual_gpu_h"] = requested_card_seconds / 3600.0
        record["actual_spent_gpu_h"] = self.actual_spent_gpu_h
        self.state["units"].append(record)
        self._event("settled", unit_id=unit_id, status=status, charged_gpu_h=record["charged_gpu_h"],
                    actual_gpu_h=record["actual_gpu_h"],
                    actual_spent_gpu_h=self.actual_spent_gpu_h,
                    uncertain=uncertain, spent_gpu_h=self.spent_gpu_h, balance_gpu_h=self.balance_gpu_h,
                    overrun_clamped=bool(overrun),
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
