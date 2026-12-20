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

import hashlib
import json
import math
import os
import re
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from r1.c3 import bc_lease_guard as BG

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
# Addendum 30a: a hard scheduler-side limit (allowed_job_duration/periodic_hold,
# U_max + 60 s reserve, staging included) bounds the job even if every release
# callback stalls; the charge while release is unconfirmed is min(U_max + 60 s,
# the scheduler limit) with no dependence on callbacks.
SCHEDULER_HARD_LIMIT_S = UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS
CHARGE_BOUND_CARD_SECONDS = min(UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS,
                                SCHEDULER_HARD_LIMIT_S)
# Addendum 33 item 2: PERIODIC_EXPR_INTERVAL=60 s can delay scheduler action.
# Setting allowed_job_duration/periodic_hold to 3,599 s keeps the worst-case
# occupancy 3,599 + 60 + 0.804 = 3,659.804 s <= 3,660 s; the charge bound stays
# 3,660 s.  The in-job U_max watchdog at 3,600 s still fires first when live.
PERIODIC_EXPR_INTERVAL_S = 60.0
REMOVAL_LATENCY_S = 0.804
SCHEDULER_JOB_LIMIT_S = 3599.0
WORST_CASE_SCHEDULER_OCCUPANCY_S = (
    SCHEDULER_JOB_LIMIT_S + PERIODIC_EXPR_INTERVAL_S + REMOVAL_LATENCY_S)
ALLOW_CHARGED_FALLBACK = False
CAPPED_ACTUAL_MARKERS = ("actual_capped", "capped_actual", "actual_spend_capped",
                         "actual_clamped", "capped_charge", "uncapped_actual_missing")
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


class B4FEnvironmentRefusal(RuntimeError):
    """A proven pre-fit/pre-label-read environment refusal (zero exposure).

    The runner settles the active audit unit as ``environment_refusal`` with
    zero fits so that the single stage-wide R1-BC-CPU-ADMISSION-RETRY allowance
    can be exercised; any other failure is settled as interrupted and never
    grants that retry.
    """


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
    """Write, fsync, rename, fsync the directory (add. 129 item 4: guard state, stops and charges survive a
    crash or power loss; before add. 129 the file was renamed without fsync)."""
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    tmp.replace(path)
    dfd = os.open(str(path.parent), os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


# The release/dead-man implementation lives in the canonical
# ``r1.c3.bc_lease_guard`` module.  These names are thin stage adapters that
# supply the §4F release-bound convention (detection + release-bound <= 60 s,
# effective callback deadline = release-bound - poll interval).
def bounded_release_callbacks(primary, fallback, unit_id: str, reason: str,
                              timeout_s: float) -> dict[str, Any]:
    return BG.bounded_release_callbacks(primary, fallback, unit_id, reason, timeout_s)


class DeadmanLeaseRelease(BG.DeadmanLeaseRelease):
    """§4F adapter over the canonical ``bc_lease_guard.DeadmanLeaseRelease``."""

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
            bound_includes_poll=True,
            include_poll_in_worst_case=False,
            clock=clock,
            schema=DEADMAN_SCHEMA,
            before_release=before_release,
        )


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


def _uncapped_actual_refusal(entries: Any) -> str | None:
    """Refuse entries whose actual spend is missing, capped or marked clamped.

    §4F addendum 30 item 4 requires uncapped actual spend for every accepted
    ledger entry; a charged-only or capped entry cannot be counted as actual S.
    """
    for i, raw in enumerate(list(entries or [])):
        if not isinstance(raw, Mapping):
            continue
        if raw.get("actual_gpu_h") is None and raw.get("actual_card_seconds") is None:
            return f"ledger_entry_{i}_missing_uncapped_actual_spend"
        if any(bool(raw.get(k)) for k in CAPPED_ACTUAL_MARKERS):
            return f"ledger_entry_{i}_capped_actual_spend"
        if raw.get("actual_is_uncapped") is False or raw.get("actual_uncapped") is False:
            return f"ledger_entry_{i}_capped_actual_spend"
        if str(raw.get("actual_spend_source") or "").casefold() in {
                "clamped", "capped", "charge", "charged"}:
            return f"ledger_entry_{i}_capped_actual_spend"
        nested = raw.get("actual_spend")
        if isinstance(nested, Mapping) and (
                bool(nested.get("capped")) or bool(nested.get("clamped"))
                or bool(nested.get("is_uncapped") is False)):
            return f"ledger_entry_{i}_capped_actual_spend"
    return None


@dataclass(frozen=True)
class LadderCeiling:
    """add. 129 item 2: the per-span held-card ceiling of a ladder span (``b4f_ladder.Ladder``), wired into
    the admission, the watchdog, the reservation and the unconfirmed-release charge of ONE unit.

    ``ceiling_card_s`` is the held card-seconds from the journaled acquisition ``t_acq`` at the latest
    release start (F - 60 s); the watchdog's own release bound (60 s) then ends at F. ``charge_bound_card_s``
    (= ceiling + 60 s = F - t_acq) is charged while a release is unconfirmed. Without a LadderCeiling every
    path keeps U_max = 3,600 card-s exactly as before."""
    t_acq: float
    ceiling_card_s: float
    charge_bound_card_s: float
    admission_reserve_gpu_s: float
    F: float

    def __post_init__(self) -> None:
        for name in ("t_acq", "ceiling_card_s", "charge_bound_card_s", "admission_reserve_gpu_s", "F"):
            v = getattr(self, name)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise ValueError(f"LadderCeiling.{name} must be finite")
        if not (0.0 < self.ceiling_card_s < self.charge_bound_card_s <= self.admission_reserve_gpu_s):
            raise ValueError("LadderCeiling needs 0 < ceiling < charge bound <= admission reserve")
        if abs(self.charge_bound_card_s - self.ceiling_card_s - RELEASE_RESERVE_CARD_SECONDS) > 1e-6:
            raise ValueError("LadderCeiling charge bound must be the ceiling plus the 60 s release bound")

    @classmethod
    def from_ladder(cls, ladder: Any) -> "LadderCeiling":
        return cls(t_acq=float(ladder.t_acq), ceiling_card_s=float(ladder.held_card_ceiling_s),
                   charge_bound_card_s=float(ladder.charge_bound_card_s),
                   admission_reserve_gpu_s=float(ladder.to_json()["admission_reserve_gpu_s"]),
                   F=float(ladder.F))

    @property
    def ceiling_gpu_h(self) -> float:
        return self.ceiling_card_s / 3600.0

    @property
    def admission_reserve_gpu_h(self) -> float:
        return self.admission_reserve_gpu_s / 3600.0

    def to_json(self) -> dict[str, Any]:
        return {"t_acq": self.t_acq, "ceiling_card_s": self.ceiling_card_s,
                "charge_bound_card_s": self.charge_bound_card_s,
                "admission_reserve_gpu_s": self.admission_reserve_gpu_s, "F": self.F}


class B4FBudgetGuard:
    """§4F hard 260 GPU-h admission guard and held-card-second watchdog."""

    # ---- add. 129 item 2: per-unit deadline and charge bound (ladder span or the U_max default) ----
    @staticmethod
    def _deadline_card_seconds(active: Mapping[str, Any] | None) -> float:
        """The held-card deadline of the active unit, counted from its ``started_at`` (admission). A ladder
        unit admitted after ``t_acq`` gets the remainder, so the watchdog fires at the same instant."""
        lad = (active or {}).get("ladder")
        if not lad:
            base = UNIT_DEADLINE_CARD_SECONDS
        else:
            late = max(0.0, float(active["started_at"]) - float(lad["t_acq"]))
            base = max(0.0, float(lad["ceiling_card_s"]) - HELD_CARDS * late)
        carried = (active or {}).get("carried")
        if carried:
            # add. 142 Q4 (INACTIVE: only admit_segment sets it): the 3,600 card-s unit allowance is carried
            # across segments of one start, never renewed; the tighter ladder remainder still applies.
            base = min(base, max(0.0, UNIT_DEADLINE_CARD_SECONDS - float(carried["held_card_s"])))
        return base

    @staticmethod
    def _charge_bound_card_seconds(active: Mapping[str, Any] | None) -> float:
        lad = (active or {}).get("ladder")
        base = CHARGE_BOUND_CARD_SECONDS if not lad else float(lad["charge_bound_card_s"])
        carried = (active or {}).get("carried")
        if carried:
            # add. 142 Q4: ONE original liability allowance per start (3,600 + 60 s), no renewed 60 s margin
            base = min(base, max(0.0, CHARGE_BOUND_CARD_SECONDS - float(carried["charged_card_s"])))
        return base

    def __init__(self, state_path: str | Path | None = None, *, cap_gpu_h: float = CAP_GPU_H,
                 deadman_primary_release: Callable[[str, str], Any] | None = None,
                 deadman_fallback_release: Callable[[str, str], Any] | None = None,
                 clock: Callable[[], float] | None = None,
                 deadman_poll_interval_s: float = 1.0,
                 require_reconciled_ledger: bool = False):
        self.state_path = Path(state_path) if state_path else None
        self.cap_gpu_h = float(cap_gpu_h)
        self.deadman_primary_release = deadman_primary_release
        self.deadman_fallback_release = deadman_fallback_release
        self.clock = clock or time.monotonic
        self.deadman_poll_interval_s = float(deadman_poll_interval_s)
        if (not math.isfinite(self.deadman_poll_interval_s)
                or self.deadman_poll_interval_s < 0.0
                or self.deadman_poll_interval_s > MAX_POLL_INTERVAL_S + 1e-9):
            raise ValueError(
                "deadman_poll_interval_s must be finite and <= 1.0 s to keep the 60 s per-host bound")
        self.require_reconciled_ledger = bool(require_reconciled_ledger)
        self._reconciled_this_process = False
        self.deadman: DeadmanLeaseRelease | None = None
        self.state: dict[str, Any] = {
            "schema": BUDGET_SCHEMA,
            "cap_gpu_h": self.cap_gpu_h,
            "spent_card_seconds": 0.0,
            "actual_spent_card_seconds": 0.0,
            "reconciled_actual_card_seconds": 0.0,
            "ledger_reconciled": not self.require_reconciled_ledger,
            "require_reconciled_ledger": self.require_reconciled_ledger,
            "ledger_reconciliation": None,
            "uncertain_card_seconds": 0.0,
            "unconfirmed_charge_card_seconds": 0.0,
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
                "scheduler_hard_limit_s": SCHEDULER_HARD_LIMIT_S,
                "scheduler_job_limit_s": SCHEDULER_JOB_LIMIT_S,
                "periodic_expr_interval_s": PERIODIC_EXPR_INTERVAL_S,
                "removal_latency_s": REMOVAL_LATENCY_S,
                "worst_case_scheduler_occupancy_s": WORST_CASE_SCHEDULER_OCCUPANCY_S,
                "charge_bound_card_seconds": CHARGE_BOUND_CARD_SECONDS,
                "allow_charged_fallback": ALLOW_CHARGED_FALLBACK,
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
            loaded.setdefault("ledger_reconciled", not self.require_reconciled_ledger)
            loaded.setdefault("ledger_reconciliation", None)
            loaded.setdefault("ledger_entries", [])
            loaded.setdefault("unconfirmed_charge_card_seconds", 0.0)
            loaded.setdefault("require_reconciled_ledger", self.require_reconciled_ledger)
            loaded["require_reconciled_ledger"] = self.require_reconciled_ledger
            if self.require_reconciled_ledger:
                # A persisted reconciled flag from an earlier process is stale:
                # require a fresh reconciliation before any admission.
                loaded["ledger_reconciled"] = False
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
        unconfirmed = float(self.state.get("unconfirmed_charge_card_seconds", 0.0)) / 3600.0
        return max(self.spent_gpu_h, self.actual_spent_gpu_h, reconciled, unconfirmed)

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

    def _note_stop(self, stop_reason: str) -> None:
        """add. 128 (D16): keep the first stop cause and every later one; ``stop_reason`` is unchanged."""
        if self.state.get("first_stop_reason") is None:
            self.state["first_stop_reason"] = str(stop_reason)
        self.state.setdefault("stop_incidents", []).append(str(stop_reason))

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
        """Reconcile cumulative S from all durable attempt records."""
        entries = list(attempt_entries or [])
        capped_error = _uncapped_actual_refusal(entries) if not error else None
        result = BG.reconcile_ledger_entries(
            entries, allow_empty=True, allow_charged_fallback=ALLOW_CHARGED_FALLBACK,
            scheduler_actual_gpu_h=scheduler_actual_gpu_h,
            error=error or capped_error, tolerance_gpu_h=tolerance_gpu_h)
        if not result["reconciled"]:
            reason = result["reason"]
            total_gpu_h = result["reconciled_actual_gpu_h"]
            self._reconciled_this_process = False
            self.state["ledger_reconciled"] = False
            self.state["ledger_reconciliation"] = {
                "at": _now_iso(), "reconciled": False, "reason": reason,
                "attempts": len(entries), "reconciled_actual_gpu_h": total_gpu_h}
            self._event("ledger_unreconciled", reason=reason, attempts=len(entries),
                        reconciled_actual_gpu_h=total_gpu_h)
            return {"reconciled": False, "reason": reason,
                    "reconciled_actual_gpu_h": total_gpu_h}
        total_card_seconds = result["total_card_seconds"]
        total_gpu_h = result["reconciled_actual_gpu_h"]
        self.state["ledger_reconciled"] = True
        self._reconciled_this_process = True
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
        """Scan durable attempt directories for terminal receipts and reconcile S.

        Any directory without ``terminal.json`` or with unknown/ambiguous state
        refuses reconciliation instead of being skipped as zero.

        add. 142 step 3 (INACTIVE: only paused starts, which no launch path makes, take these branches): a
        directory without ``terminal.json`` whose ``segments/`` hold only complete, verified paused records is an
        OPEN segmented start, counted at its segments' charges and marked exposed (so no new attempt of that
        start is admissible); a claimed or admitted generation without its paused record is in flight and
        refuses. A segmented start's terminal counts the whole start (every segment plus the last), never only
        its last segment.
        """
        excluded = {Path(p).resolve() for p in exclude_paths if p is not None}
        open_entries: list[dict[str, Any]] = []
        open_paths: list[Path] = []
        seen: set[Path] = set()
        for root in roots:
            base = Path(root) if root is not None else None
            if base is None or not base.is_dir():
                continue
            for child in sorted(base.iterdir()):
                try:
                    resolved = child.resolve()
                except OSError:
                    continue
                if resolved in excluded or resolved in seen or not child.is_dir():
                    continue
                seen.add(resolved)
                if (child / "terminal.json").exists() or not (child / "segments").is_dir():
                    continue
                try:
                    open_entries.append(self._open_segment_entry(child))
                except B4FBudgetStop as exc:
                    return self.reconcile_ledger([], error=f"open_segment_ambiguous:{child.name}:{exc}")
                open_paths.append(child)
        scanned = BG.scan_attempt_directories(
            roots, exclude_paths=tuple(exclude_paths) + tuple(open_paths), allow_empty=True,
            require_terminal_status=True)
        if not scanned["reconciled"]:
            err = str(scanned.get("reason") or "scan_error")
            if err.startswith("ledger_error: "):
                err = err[len("ledger_error: "):]
            return self.reconcile_ledger([], error=err)
        entries = list(scanned.get("entries") or [])
        for i, entry in enumerate(entries):
            receipt = entry.get("receipt") if isinstance(entry.get("receipt"), Mapping) else {}
            if receipt.get("kind") != "start_terminal":
                continue
            try:
                entries[i] = self._segmented_terminal_entry(entry, receipt)
            except B4FBudgetStop as exc:
                return self.reconcile_ledger([], error=f"segmented_terminal_ambiguous:{entry.get('attempt_id')}:{exc}")
        return self.reconcile_ledger(entries + open_entries)

    @staticmethod
    def segment_digest(record: Mapping[str, Any]) -> str:
        """The immutable digest of one paused segment record (as written by ``_segment_bookkeeping``)."""
        return hashlib.sha256(json.dumps(
            {k: record[k] for k in ("unit_id", "status", "charged_card_seconds", "generation")},
            sort_keys=True).encode()).hexdigest()

    @classmethod
    def read_segment_records(cls, attempt_dir: str | Path) -> list[dict[str, Any]]:
        """add. 142 step 3: the verified paused records of one attempt directory, generations 1..n in order.
        Refuses (B4FBudgetStop) a gap, a misnamed, unreadable or non-paused record, a digest mismatch, two
        unit IDs, and a claimed or admitted generation (``segments/NNN/``) beyond n+1 or without a record
        when it is not the last."""
        seg_dir = Path(attempt_dir) / "segments"
        files = sorted(seg_dir.glob("paused-*.json")) if seg_dir.is_dir() else []
        records: list[dict[str, Any]] = []
        for i, path in enumerate(files, start=1):
            if path.name != f"paused-{i:03d}.json":
                raise B4FBudgetStop(f"segment records are not contiguous at {path.name}")
            try:
                rec = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as exc:
                raise B4FBudgetStop(f"unreadable segment record {path.name}") from exc
            if (not isinstance(rec, Mapping) or rec.get("status") != "paused" or rec.get("kind") != "segment"
                    or rec.get("generation") != i):
                raise B4FBudgetStop(f"malformed segment record {path.name}")
            if rec.get("segment_sha256") != cls.segment_digest(rec):
                raise B4FBudgetStop(f"segment digest mismatch in {path.name}")
            if records and rec.get("unit_id") != records[0].get("unit_id"):
                raise B4FBudgetStop("segment records of two units in one attempt directory")
            records.append(dict(rec))
        return records

    def _open_segment_entry(self, attempt_dir: Path) -> dict[str, Any]:
        records = self.read_segment_records(attempt_dir)
        if not records:
            raise B4FBudgetStop("segments/ without a paused record")
        n = len(records)
        claimed = sorted(p.name for p in (attempt_dir / "segments").iterdir() if p.is_dir())
        if any(not name.isdigit() or int(name) < 2 or int(name) > n for name in claimed):
            # a resumed generation (n + 1) that is claimed or admitted but neither paused nor terminal is in
            # flight (or the root is unknown): its charge is not yet attributable, so refuse
            raise B4FBudgetStop(f"segment generation in flight or unknown: {claimed}")
        unit_id = str(records[0]["unit_id"])
        digests = [r["segment_sha256"] for r in records]
        if unit_id in (self.state.get("closed_starts") or {}):
            raise B4FBudgetStop("the guard has the start's terminal settlement but the directory has none")
        known = (self.state.get("open_starts") or {}).get(unit_id)
        if known is not None and list(known.get("segments") or []) != digests:
            raise B4FBudgetStop("segment records differ from the guard's open start")
        total = float(sum(max(float(r["charged_card_seconds"]), float(r.get("actual_card_seconds") or 0.0))
                          for r in records))
        attempt_id = attempt_dir.name
        try:
            original = json.loads((attempt_dir / "admission.json").read_text(encoding="utf-8"))
            if isinstance(original, Mapping) and original.get("attempt_id"):
                attempt_id = str(original["attempt_id"])
        except (OSError, json.JSONDecodeError):
            pass
        return {"attempt_id": attempt_id, "unit_id": unit_id, "status": None, "open_segments": n,
                "segment_sha256": digests, "actual_card_seconds": total, "charged_card_seconds": total,
                "completed_arms": [], "outcome": None, "exposed": True, "terminal_path": None,
                "receipt": {"kind": "open_segmented_start", "unit_id": unit_id, "segments": digests,
                            "exposed": True}}

    def _segmented_terminal_entry(self, entry: Mapping[str, Any], receipt: Mapping[str, Any]) -> dict[str, Any]:
        term_path = entry.get("terminal_path")
        records = self.read_segment_records(Path(str(term_path)).parent) if term_path else []
        digests = [r["segment_sha256"] for r in records]
        if digests != list(receipt.get("start_segments") or []):
            raise B4FBudgetStop("the terminal's segment digests differ from the segment records")
        last = _as_finite_float(receipt.get("actual_card_seconds"))
        if last is None or last < 0.0:
            raise B4FBudgetStop("the terminal's last-segment actual is not finite")
        total = float(sum(max(float(r["charged_card_seconds"]), float(r.get("actual_card_seconds") or 0.0))
                          for r in records)) + last
        out = dict(entry)
        out["actual_card_seconds"] = total
        out["actual_gpu_h"] = total / 3600.0
        out["exposed"] = True
        out["start_segments"] = digests
        return out

    def check_recovery_eligibility(self, unit_id: str, attempt_id: str,
                                   ledger_entries: list[Mapping[str, Any]]) -> dict[str, Any]:
        """Allow only the single recovery after an explicit zero-exposure admission failure."""
        return BG.check_recovery_eligibility(unit_id, attempt_id, ledger_entries)

    def persist_stop_before_release(self, unit_id: str, reason: str, *,
                                    stop_reason: str | None = None,
                                    extra: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Persist the STOP durably before any release callback is invoked."""
        self.state["stopped"] = True
        self.state["stop_reason"] = stop_reason or ("budget_stop_" + str(reason))
        self._note_stop(self.state["stop_reason"])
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

    def require_admissible(self, unit_id: str, projected_gpu_h: float = U_MAX_GPU_H, *,
                           ladder: LadderCeiling | None = None) -> dict[str, Any]:
        decision = self.can_admit(projected_gpu_h, ladder=ladder)
        if not decision["admit"]:
            if not self.state["stopped"] and decision["reason"] == "insufficient_balance_for_U_max_R_H":
                self.state["stopped"] = True
                self.state["stop_reason"] = "budget_stop_before_admission"
                self._note_stop(self.state["stop_reason"])
                self._event("budget_stop_before_admission",
                            balance_gpu_h=self.admission_balance_gpu_h,
                            required_gpu_h=(ladder.admission_reserve_gpu_h if ladder else ADMIT_RESERVE_GPU_H),
                            candidate_unit=unit_id)
            raise B4FBudgetStop(f"cannot admit {unit_id}: {decision['reason']}")
        return decision

    def can_admit(self, projected_gpu_h: float = U_MAX_GPU_H, *,
                  ladder: LadderCeiling | None = None) -> dict[str, Any]:
        """add. 129: with ``ladder`` (a ladder span) U_max is the span's held-card ceiling and the reserve
        is the ladder's admission reserve (span R + R_GPU_H + H_GPU_H); without it nothing changes."""
        detail = (self.state.get("ledger_reconciliation") or {}).get("reason")
        u_max_gpu_h = ladder.ceiling_gpu_h if ladder is not None else U_MAX_GPU_H
        reserve_gpu_h = ladder.admission_reserve_gpu_h if ladder is not None else ADMIT_RESERVE_GPU_H
        decision = BG.admission_decision(
            projected_gpu_h=projected_gpu_h, u_max_gpu_h=u_max_gpu_h,
            balance_gpu_h=self.admission_balance_gpu_h,
            reserve_gpu_h=reserve_gpu_h,
            stopped=bool(self.state["stopped"]),
            stop_reason=self.state.get("stop_reason"),
            ledger_reconciled=(
                bool(self.state.get("ledger_reconciled",
                                    not self.require_reconciled_ledger))
                and (not self.require_reconciled_ledger
                     or self._reconciled_this_process)),
            ledger_detail=detail,
            primary_release_present=self.deadman_primary_release is not None,
            fallback_release_present=self.deadman_fallback_release is not None,
            projected_reason="projected_cost_exceeds_U_max",
            insufficient_reason="insufficient_balance_for_U_max_R_H",
            extra={"S_gpu_h": self.accounting_spend_gpu_h,
                   "Q_gpu_h": float(self.state["outstanding_reserved_gpu_h"])})
        return decision

    def admit(self, unit_id: str, held_cards: list[str], now: float, *,
              projected_gpu_h: float = U_MAX_GPU_H,
              evidence: Mapping[str, Any] | None = None,
              ladder: LadderCeiling | None = None,
              _segment: Mapping[str, Any] | None = None) -> dict[str, Any]:
        # add. 142 Q4/Q5: a start with paused segments is re-admitted only through admit_segment (carried
        # allowance); a start whose segments were closed by a terminal settlement is never admitted again.
        if _segment is None and str(unit_id) in (self.state.get("open_starts") or {}):
            raise B4FBudgetStop(f"cannot admit {unit_id}: start has paused segments (admit_segment only)")
        if str(unit_id) in (self.state.get("closed_starts") or {}):
            raise B4FBudgetStop(f"cannot admit {unit_id}: segmented start already has its terminal settlement")
        if ladder is not None and projected_gpu_h == U_MAX_GPU_H:
            projected_gpu_h = ladder.ceiling_gpu_h
        decision = self.require_admissible(unit_id, projected_gpu_h, ladder=ladder)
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
        if ladder is not None:
            # add. 129 item 2: the ladder's held-card ceiling replaces U_max = 3,600 card-s for this unit.
            active["ladder"] = ladder.to_json()
        if _segment is not None:
            active["segment"] = dict(_segment)
            active["carried"] = {"held_card_s": float(_segment["carried_card_s"]),
                                 "charged_card_s": float(_segment["carried_card_s"])}
        # add. 129 item 4: the wall-clock instant of ``now`` (the guard clock may be monotonic), so the
        # surviving controller can charge to its wall-clock release confirmation.
        active["started_at_wall"] = time.time() - (self.clock() - float(now))
        self.state["active"] = active
        self.state["outstanding_reserved_gpu_h"] = (ladder.ceiling_gpu_h if ladder is not None
                                                    else U_MAX_GPU_H)
        if _segment is not None:
            self.state["outstanding_reserved_gpu_h"] = float(_segment["remaining_card_s"]) / 3600.0
        # One reconciliation is consumed by one admission (addendum 15 item 2);
        # the next admission needs a fresh reconciliation in this process.
        self._reconciled_this_process = False
        self.state["ledger_reconciled"] = not self.require_reconciled_ledger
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
                    reserved_gpu_h=self.state["outstanding_reserved_gpu_h"], held_cards=list(held_cards),
                    deadline_card_seconds=self._deadline_card_seconds(active),
                    acquired_at=now_float, deadman_started=True)
        return dict(active)

    def admit_segment(self, unit_id: str, held_cards: list[str], now: float, *, generation: int,
                      checkpoint_sha256: str, completion_need_card_s: float,
                      carried_check_card_s: float | None = None, ladder: LadderCeiling | None = None,
                      evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """add. 142 Q3/Q4 (Science checkpoint ruling; INACTIVE: no launch path calls it). Re-admit the next
        segment of a start whose previous segment settled ``paused``.

        The carried allowance is derived from this guard's OWN durable segment records (never from the
        caller or the checkpoint; ``carried_check_card_s`` is only cross-checked). The segment is admitted
        against ``3,600 - carried`` and any tighter ladder remainder (the runner passes the ladder ceiling of
        the ORIGINAL span re-based to now, so waiting consumes absolute slack and F is unchanged), with one
        liability allowance per start and no renewed 60 s margin. It refuses a non-next generation, another
        card, a changed ladder F, a missing checkpoint digest and too little time for completion and hand-back.
        A guard-wide STOP still refuses (admit -> require_admissible)."""
        open_starts = self.state.get("open_starts") or {}
        entry = open_starts.get(str(unit_id))
        if entry is None:
            raise B4FBudgetStop(f"cannot admit a segment of {unit_id}: no paused segment")
        if self.state["active"] is not None:
            raise B4FBudgetStop("another unit is active")
        if type(generation) is not int or generation != int(entry["generation"]) + 1:
            raise B4FBudgetStop(f"segment generation {generation!r} is not {int(entry['generation']) + 1}")
        if list(held_cards) != list(entry["held_cards"]):
            raise B4FBudgetStop("a segment resumes on the original card only")
        if not isinstance(checkpoint_sha256, str) or len(checkpoint_sha256) != 64:
            raise B4FBudgetStop("a segment admission binds the checkpoint digest")
        segs = [u for u in self.state.get("units") or []
                if u.get("unit_id") == unit_id and u.get("kind") == "segment" and u.get("status") == "paused"]
        if len(segs) != int(entry["generation"]):
            raise B4FBudgetStop("segment records do not match the open start (refuse and reconcile)")
        carried = float(sum(float(u["charged_card_seconds"]) for u in segs))
        if abs(carried - float(entry["carried_card_s"])) > 1e-6:
            raise B4FBudgetStop("carried allowance inconsistent with the segment records")
        if carried_check_card_s is not None and abs(float(carried_check_card_s) - carried) > 1e-6:
            raise B4FBudgetStop(f"carried allowance mismatch: checkpoint {carried_check_card_s} vs guard {carried}")
        if (entry.get("ladder_F") is None) != (ladder is None) or (
                ladder is not None and abs(float(ladder.F) - float(entry["ladder_F"])) > 1e-6):
            raise B4FBudgetStop("a segment keeps the original ladder span (F)")
        need = _as_finite_float(completion_need_card_s)
        if need is None or need <= 0.0:
            raise B4FBudgetStop("completion_need_card_s must be finite and > 0")
        remaining = UNIT_DEADLINE_CARD_SECONDS - carried
        if ladder is not None:
            remaining = min(remaining, float(ladder.ceiling_card_s))
        if remaining <= 0.0 or remaining + 1e-9 < need:
            raise B4FBudgetStop(f"insufficient remaining allowance {remaining:g} card-s for need {need:g}")
        seg = {"generation": int(generation), "checkpoint_sha256": checkpoint_sha256,
               "carried_card_s": carried, "remaining_card_s": remaining, "completion_need_card_s": need}
        active = self.admit(unit_id, held_cards, now, projected_gpu_h=remaining / 3600.0, evidence=evidence,
                            ladder=ladder, _segment=seg)
        self._event("segment_admitted", unit_id=unit_id, generation=int(generation),
                    carried_card_s=carried, remaining_card_s=remaining)
        return active

    def mark_release_unconfirmed(self, unit_id: str, release_result: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """Charge the active unit up to the callback-independent hard bound.

        Until a release is confirmed the ledger charges min(U_max + 60 s, the
        scheduler limit), not only up to the last poll.  The poller and active
        state stay alive; no scientific outcome is assigned.
        """
        active = self.state.get("active")
        bound = float(self._charge_bound_card_seconds(active))
        if active is None or str(active.get("unit_id")) != str(unit_id):
            raise ValueError(
                f"no active unit matches {unit_id!r}; refusing to charge an unconfirmed release")
        active["release_unconfirmed"] = True
        active["charge_bound_card_seconds"] = bound
        active["scheduler_hard_limit_s"] = SCHEDULER_HARD_LIMIT_S
        active["scheduler_job_limit_s"] = SCHEDULER_JOB_LIMIT_S
        self.state["unconfirmed_charge_card_seconds"] = max(
            float(self.state.get("unconfirmed_charge_card_seconds", 0.0)), bound)
        self._event("release_unconfirmed_charge_bound", unit_id=unit_id,
                    charge_bound_card_seconds=bound,
                    scheduler_hard_limit_s=SCHEDULER_HARD_LIMIT_S,
                    scheduler_job_limit_s=SCHEDULER_JOB_LIMIT_S,
                    callback_independent=True,
                    S_gpu_h=self.accounting_spend_gpu_h,
                    release_result=dict(release_result or {}))
        return {"unit_id": unit_id, "charge_bound_card_seconds": bound,
                "charge_bound_gpu_h": bound / 3600.0,
                "scheduler_hard_limit_s": SCHEDULER_HARD_LIMIT_S,
                "scheduler_job_limit_s": SCHEDULER_JOB_LIMIT_S,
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
            counted = self._charge_bound_card_seconds(active)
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
                counted = self._charge_bound_card_seconds(active)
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
        deadline = self._deadline_card_seconds(active)
        result = {"action": "continue", "card_seconds": card_seconds,
                  "uncertain": counted["uncertain"],
                  "deadline_card_seconds": deadline,
                  "remaining_after_count_gpu_h": self.cap_gpu_h - (self.spent_gpu_h + card_seconds / 3600.0)}
        if counted["uncertain"]:
            self.state["uncertain_card_seconds"] = max(self.state["uncertain_card_seconds"], card_seconds)
        trigger = card_seconds + 1e-9 >= deadline or bool(counted.get("invalid_telemetry"))
        if self.cap_gpu_h - (self.spent_gpu_h + card_seconds / 3600.0) < R_GPU_H + H_GPU_H - 1e-9:
            trigger = True
        if trigger and not active["deadline_triggered"]:
            active["deadline_triggered"] = True
            if card_seconds + 1e-9 >= deadline:
                reason = "held_card_seconds_deadline"
            elif counted.get("invalid_telemetry") or active.get("telemetry_invalid"):
                reason = "invalid_or_untrusted_telemetry"
            else:
                reason = "balance_reserve_would_be_exhausted"
            self.state["stopped"] = True
            self.state["stop_reason"] = "budget_stop_" + reason
            self._note_stop(self.state["stop_reason"])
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
        if status == "paused":
            # add. 142 Q5 (INACTIVE): a nonterminal disposition. Only a clean pause qualifies: no STOP, no
            # deadline or uncertain count, a confirmed release and a finite through-release charge within the
            # balance. Anything else is refused here and must settle ``stopped``. No outcome, no endpoint.
            paused_actual = _as_finite_float(actual_card_seconds) if actual_card_seconds is not None else None
            if (self.state["stopped"] or active.get("deadline_triggered") or active.get("uncertain")
                    or active.get("release_unconfirmed") or paused_actual is None or paused_actual < 0.0
                    or outcome is not None):
                raise B4FBudgetStop("a pause needs a clean confirmed release, no STOP and no outcome")
            if paused_actual > max(0.0, (self.cap_gpu_h - self.spent_gpu_h) * 3600.0) + 1e-6:
                raise B4FBudgetStop("a pause charge above the balance is an overrun (settle stopped)")
        actual = _as_finite_float(actual_card_seconds) if actual_card_seconds is not None else None
        base_uncertain = (bool(active.get("deadline_triggered")) or bool(active.get("uncertain"))
                          or bool(active.get("release_unconfirmed"))
                          or actual is None or actual < 0.0)
        if base_uncertain:
            charged = max(float(active["observed_card_seconds"]), self._charge_bound_card_seconds(active))
        else:
            charged = actual
        if not math.isfinite(charged) or charged < 0.0:
            charged = self._charge_bound_card_seconds(active)
            base_uncertain = True
        available_card_seconds = max(0.0, (self.cap_gpu_h - self.spent_gpu_h) * 3600.0)
        overrun = charged > available_card_seconds + 1e-6
        requested_card_seconds = charged
        if overrun:
            self.state["stopped"] = True
            self.state["stop_reason"] = "budget_stop_overrun_attempt"
            self._note_stop(self.state["stop_reason"])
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
        self.state["unconfirmed_charge_card_seconds"] = 0.0
        self.state["active"] = None
        if self.deadman is not None:
            self.deadman.stop()
        record["actual_card_seconds"] = requested_card_seconds
        record["actual_gpu_h"] = requested_card_seconds / 3600.0
        record["actual_spent_gpu_h"] = self.actual_spent_gpu_h
        self._segment_bookkeeping(unit_id, active, record, status)
        self.state["units"].append(record)
        self._event("settled", unit_id=unit_id, status=status,
                    charged_gpu_h=record["charged_gpu_h"],
                    actual_gpu_h=record["actual_gpu_h"],
                    actual_spent_gpu_h=self.actual_spent_gpu_h,
                    uncertain=uncertain, spent_gpu_h=self.spent_gpu_h,
                    balance_gpu_h=self.balance_gpu_h, overrun_clamped=bool(overrun),
                    scientific_outcome_assigned=record["scientific_outcome_assigned"])
        return dict(record)

    def _segment_bookkeeping(self, unit_id: str, active: Mapping[str, Any], record: dict[str, Any],
                             status: str) -> None:
        """add. 142 Q5: immutable segment records, aggregated exactly once per start. A ``paused`` record is
        a segment (kind ``segment``) and opens or extends the start; the next settlement of any other status
        of a segmented start is its ONE terminal disposition, carrying every segment by digest and the start
        total. Unsegmented units are unchanged (no extra key)."""
        open_starts = self.state.setdefault("open_starts", {})
        seg = active.get("segment") or {}
        generation = int(seg.get("generation", 1))
        if status == "paused":
            record["kind"] = "segment"
            record["generation"] = generation
            record["outcome"] = None
            record["scientific_outcome_assigned"] = False
            record["uncertain"] = False
            record["segment_sha256"] = self.segment_digest(record)
            entry = open_starts.get(str(unit_id))
            if entry is None:
                lad = active.get("ladder") or {}
                entry = {"generation": 0, "held_cards": list(active["held_cards"]), "carried_card_s": 0.0,
                         "ladder_F": lad.get("F"), "segments": []}
            entry["generation"] = generation
            entry["carried_card_s"] = float(entry["carried_card_s"]) + float(record["charged_card_seconds"])
            entry["segments"] = list(entry["segments"]) + [record["segment_sha256"]]
            open_starts[str(unit_id)] = entry
            return
        entry = open_starts.pop(str(unit_id), None)
        if entry is None:
            return
        record["kind"] = "start_terminal"
        record["generation"] = generation
        record["start_segments"] = list(entry["segments"])
        record["start_charged_card_seconds"] = float(entry["carried_card_s"]) + float(record["charged_card_seconds"])
        self.state.setdefault("closed_starts", {})[str(unit_id)] = {
            "status": status, "segments": list(entry["segments"]),
            "start_charged_card_seconds": record["start_charged_card_seconds"]}

    def stop_open_start(self, unit_id: str, *, cause: str, generation: int,
                        evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """add. 142 Q7 (INACTIVE). A failed re-entry (the next segment was claimed but its admission refused)
        settles the paused start ``stopped``, never ``interrupted``: the start's ONE terminal disposition, with
        the first ``unit_stop`` cause, no outcome, every earlier segment by digest and no further charge (the
        refused segment held no card under this guard). The STOP is persisted like every unit stop."""
        entry = (self.state.get("open_starts") or {}).get(str(unit_id))
        if entry is None:
            raise B4FBudgetStop(f"cannot stop {unit_id}: no paused segment")
        active = self.state.get("active")
        if active is not None and str(active.get("unit_id")) == str(unit_id):
            raise B4FBudgetStop("the segment is admitted: settle it (stopped) instead")
        if type(generation) is not int or generation != int(entry["generation"]) + 1:
            raise B4FBudgetStop(f"failed re-entry generation {generation!r} is not {int(entry['generation']) + 1}")
        stop_reason = "budget_stop_" + str(cause)
        self.state["stopped"] = True
        self.state["stop_reason"] = stop_reason
        self._note_stop(stop_reason)
        ev = dict(evidence or {})
        ev.update({"failed_recovery": True, "interrupted": True, "scientific_outcome_assigned": False,
                   "unit_stop": str(self.state.get("first_stop_reason") or stop_reason)})
        record: dict[str, Any] = {
            "unit_id": str(unit_id), "status": "stopped", "charged_card_seconds": 0.0, "charged_gpu_h": 0.0,
            "requested_card_seconds": 0.0, "overrun_clamped": False, "uncertain": True,
            "scientific_outcome_assigned": False, "outcome": None, "evidence": ev, "settled_at": _now_iso(),
            "actual_card_seconds": 0.0, "actual_gpu_h": 0.0, "actual_spent_gpu_h": self.actual_spent_gpu_h}
        self._segment_bookkeeping(str(unit_id), {"held_cards": list(entry["held_cards"]),
                                                 "segment": {"generation": int(generation)}}, record, "stopped")
        self.state["units"].append(record)
        self._event("segment_reentry_failed", unit_id=str(unit_id), generation=int(generation),
                    stop_reason=stop_reason, unit_stop=ev["unit_stop"], scientific_outcome_assigned=False)
        return dict(record)

    def recover_dead_unit(self, unit_id: str, *, cause: str,
                          release_confirmed_at: float | None = None,
                          release_result: Mapping[str, Any] | None = None,
                          accounting_version: str | None = None) -> dict[str, Any]:
        """add. 129 item 4: the surviving controller's recovery of a unit whose process died (or was cut)
        while its admission was still active in this durable state (interrupted, unsealed work included).

        Reloads nothing from the dead process: ``self.state`` is this durable file. The STOP is persisted
        first (cause kept as an incident if a stop exists), then the unit is settled ``stopped``: charged its
        held card-seconds up to the controller's confirmed release (never below the observed count), or the
        callback-independent charge bound when the release is unconfirmed. No outcome is assigned.
        Idempotent: a second call finds no active unit and returns the earlier settlement."""
        active = self.state.get("active")
        if active is None:
            for rec in reversed(self.state.get("units") or []):
                if rec.get("unit_id") == unit_id:
                    return {"recovered": False, "already_settled": True, "settlement": dict(rec)}
            return {"recovered": False, "already_settled": False, "reason": "no_active_unit"}
        if str(active.get("unit_id")) != str(unit_id):
            raise ValueError(f"active unit {active.get('unit_id')!r} is not {unit_id!r}")
        stop_reason = "budget_stop_" + str(cause)
        if not self.state.get("stopped"):
            self.state["stopped"] = True
            self.state["stop_reason"] = stop_reason
        self._note_stop(stop_reason)
        self._event("dead_unit_stop_persisted", unit_id=unit_id, cause=str(cause),
                    first_stop_reason=self.state.get("first_stop_reason"))
        actual: float | None = None
        if release_confirmed_at is not None:
            # the controller confirms on the wall clock: compare with the admission's wall-clock instant
            started = _as_finite_float(active.get("started_at_wall", active.get("started_at")))
            confirmed = _as_finite_float(release_confirmed_at)
            if started is not None and confirmed is not None and confirmed >= started:
                actual = max(float(active.get("observed_card_seconds") or 0.0),
                             len(active["held_cards"]) * (confirmed - started))
        if actual is None:
            active["release_unconfirmed"] = True
        evidence = dict(active.get("evidence") or {})
        evidence.update(interrupted=True, scientific_outcome_assigned=False, recovered_by_controller=True,
                        recovery_cause=str(cause), release_confirmed_at=release_confirmed_at,
                        release_result=dict(release_result or {}))
        # add. 140 F2: record the accounting version of this settlement. The admitted version (the runner put it
        # in the durable admission evidence) governs; a caller's version is a fallback for an admission that
        # predates add. 140; a disagreement is kept, never resolved silently; no version is recorded as None.
        # The charge itself is unchanged: through the confirmed release, or the charge bound when unconfirmed.
        admitted_version = (active.get("evidence") or {}).get("accounting_version")
        passed_version = None if accounting_version is None else str(accounting_version)
        if admitted_version is not None:
            evidence["accounting_version"] = str(admitted_version)
            evidence["accounting_version_source"] = "admission"
            if passed_version is not None and passed_version != str(admitted_version):
                evidence["accounting_version_conflict"] = {"admitted": str(admitted_version),
                                                           "passed": passed_version}
        elif passed_version is not None:
            evidence["accounting_version"] = passed_version
            evidence["accounting_version_source"] = "recovery_caller"
        else:
            evidence["accounting_version"] = None
            evidence["accounting_version_source"] = "unrecorded"
        evidence["recovery_charge_basis"] = ("through_confirmed_release" if actual is not None
                                             else "charge_bound_release_unconfirmed")
        # add. 142 Q7: the failed recovery is a unit stop with the FIRST cause recorded in the settlement
        # evidence (the reporting reader can prefer it under a reviewed analysis pin); never ``interrupted``.
        evidence.setdefault("unit_stop", str(self.state.get("first_stop_reason") or stop_reason))
        record = self.settle(unit_id, actual_card_seconds=actual, status="stopped", evidence=evidence)
        return {"recovered": True, "already_settled": False, "settlement": record}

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
AUDIT_K = 10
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
REFIT_CONSUMPTION_SCHEMA = "b4f_refit_consumption/v1"
REFIT_TERMINAL_SCHEMA = "b4f_refit_terminal/v1"
AUDIT_CONSUMPTION_SCHEMA = "b4f_audit_consumption/v1"
AUDIT_TERMINAL_SCHEMA = "b4f_audit_terminal/v1"
WEIGHT_GATE_SCHEMA = "b4f_loaded_weight_gate/v1"
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")


class B4FWeightGateStop(RuntimeError):
    """The pre-campaign loaded-weight gate failed; stage STOP before exposure."""


def _valid_hex64(value: Any) -> bool:
    return isinstance(value, str) and bool(HEX64_RE.fullmatch(value))


def _finite_number(value: Any) -> bool:
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(float(value)))


def _strict_json(path: Path, what: str) -> Any:
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise B4FBudgetStop(f"{what} is not a regular file: {path}")

    def no_dups(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"duplicate key {key!r}")
            out[key] = value
        return out

    try:
        return json.loads(path.read_text(), object_pairs_hook=no_dups)
    except Exception as exc:
        raise B4FBudgetStop(
            f"{what} is malformed or ambiguous: {type(exc).__name__}: {exc}") from exc


def _atomic_json_durable(path: Path, data: Mapping[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    _atomic_json(path, data)


def _consumption_root_for(state_path: Path | None, explicit: str | Path | None,
                          label: str) -> Path | None:
    # Keep consumption records as flat files beside the guard state so a
    # launch-root scan never mistakes a consumption directory for an attempt.
    if explicit is not None:
        return Path(explicit)
    if state_path is not None:
        return state_path.parent
    return None


class B4FRefitGuard:
    """Enforce the two one-time locked refits (cap 2 GPU-h, one attempt each).

    A durable consumption record (refit name, recipe/inputs digests, start
    time, ``consumed: true``) is written before each refit.  A record without a
    terminal receipt is refused on restart, and any ambiguous/duplicate record
    refuses the refit.  Refits have no recovery.
    """

    def __init__(self, state_path: str | Path | None = None, *, cap_gpu_h: float = REFIT_CAP_GPU_H,
                 consumption_root: str | Path | None = None):
        self.state_path = Path(state_path) if state_path else None
        self.consumption_root = _consumption_root_for(self.state_path, consumption_root, "refit")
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

    def _handled_dir(self) -> Path | None:
        return self.consumption_root

    def _prefix(self) -> str:
        return self.state_path.stem if self.state_path is not None else "b4f"

    def _consumption_path(self, refit_id: str) -> Path:
        return self._handled_dir() / (
            f"{self._prefix()}_refit_{refit_id}.consumption.json")

    def _terminal_path(self, refit_id: str) -> Path:
        return self._handled_dir() / (
            f"{self._prefix()}_refit_{refit_id}.terminal.json")

    def _validate_consumption_record(self, refit_id: str) -> dict[str, Any] | None:
        d = self._handled_dir()
        if d is None or not d.exists():
            return None
        if not d.is_dir():
            raise B4FBudgetStop("refit consumption path is not a directory; ambiguous")
        cp, tp = self._consumption_path(refit_id), self._terminal_path(refit_id)
        allowed = {cp.name, tp.name}
        token = f"{self._prefix()}_refit_{refit_id}."
        unexpected = sorted(p.name for p in d.iterdir()
                            if p.name.startswith(token) and p.name not in allowed)
        if unexpected:
            raise B4FBudgetStop(
                f"ambiguous refit consumption records for {refit_id}: {unexpected}")
        if cp.exists():
            rec = _strict_json(cp, f"refit consumption record {refit_id}")
            if (not isinstance(rec, Mapping)
                    or rec.get("schema") != REFIT_CONSUMPTION_SCHEMA
                    or rec.get("refit_id") != refit_id
                    or rec.get("consumed") is not True
                    or not _valid_hex64(rec.get("recipe_sha256"))
                    or not _valid_hex64(rec.get("inputs_sha256"))
                    or not _finite_number(rec.get("started_at"))
                    or float(rec.get("started_at")) < 0.0):
                raise B4FBudgetStop(
                    f"refit consumption record {refit_id} is malformed or ambiguous")
            if tp.exists():
                term = _strict_json(tp, f"refit terminal receipt {refit_id}")
                if (not isinstance(term, Mapping)
                        or term.get("schema") != REFIT_TERMINAL_SCHEMA
                        or term.get("refit_id") != refit_id
                        or term.get("terminal") is not True
                        or not isinstance(term.get("status"), str)
                        or not _finite_number(term.get("actual_gpu_h"))
                        or not _finite_number(term.get("charged_gpu_h"))
                        or (term.get("weights_sha256") is not None
                            and not _valid_hex64(term.get("weights_sha256")))):
                    raise B4FBudgetStop(
                        f"refit terminal receipt {refit_id} is malformed or ambiguous")
                return {"record": dict(rec), "terminal": dict(term)}
            return {"record": dict(rec), "terminal": None}
        if tp.exists():
            raise B4FBudgetStop(
                f"refit terminal receipt {refit_id} exists without consumption record; ambiguous")
        return None

    def admit(self, refit_id: str, now: float, *,
              projected_gpu_h: float = 0.0,
              recipe_sha256: str | None = None,
              inputs_sha256: str | None = None) -> dict[str, Any]:
        if self.state_path is None or self.consumption_root is None:
            raise B4FBudgetStop(
                "refit admission requires durable guard state and consumption roots")
        if refit_id not in REFIT_IDS:
            raise B4FBudgetStop(f"unknown refit id {refit_id!r}")
        if self.state["stopped"]:
            raise B4FBudgetStop(self.state["stop_reason"] or "refit_guard_stopped")
        existing = self._validate_consumption_record(refit_id)
        if existing is not None:
            if existing["terminal"] is None:
                raise B4FBudgetStop(
                    f"refit {refit_id} has a consumption record without a terminal receipt; refuse")
            raise B4FBudgetStop(f"refit {refit_id} is a consumed one-time operation; no repeat")
        if refit_id in self.state["attempts"]:
            raise B4FBudgetStop(
                f"refit {refit_id} has guard state but no consumption record; ambiguous")
        for rid in sorted(self.state["attempts"]):
            if self._validate_consumption_record(rid) is None:
                raise B4FBudgetStop(
                    f"refit {rid} has guard state but no consumption record; ambiguous")
        if not _valid_hex64(recipe_sha256) or not _valid_hex64(inputs_sha256):
            raise B4FBudgetStop(
                "refit admission requires valid recipe_sha256 and inputs_sha256 digests")
        remaining = self.cap_gpu_h - float(self.state["charged_gpu_h"])
        projected = max(0.0, float(projected_gpu_h))
        if projected > remaining + 1e-12:
            self.state["stopped"] = True
            self.state["stop_reason"] = "refit_cap_exceeded"
            self._save()
            raise B4FBudgetStop("refit admission exceeds the 2 GPU-h refit cap")
        d = self._handled_dir()
        if d is None:
            raise B4FBudgetStop("refit consumption root is required")
        d.mkdir(parents=True, exist_ok=True)
        record_path = self._consumption_path(refit_id)
        _atomic_json_durable(record_path, {
            "schema": REFIT_CONSUMPTION_SCHEMA, "refit_id": refit_id,
            "recipe_sha256": recipe_sha256, "inputs_sha256": inputs_sha256,
            "started_at": float(now), "started_utc": utc(now),
            "projected_gpu_h": projected, "consumed": True,
        })
        self.state["attempts"][refit_id] = {
            "started_at": float(now), "projected_gpu_h": projected, "status": "active",
            "recipe_sha256": recipe_sha256, "inputs_sha256": inputs_sha256,
            "consumption_record": str(record_path) if record_path is not None else None}
        self.state["units"].append({"refit_id": refit_id, "event": "admitted",
                                    "at": _now_iso()})
        self._save()
        return {"refit_id": refit_id, "remaining_gpu_h_before": remaining,
                "projected_gpu_h": projected,
                "consumption_record": str(record_path) if record_path is not None else None}

    def settle(self, refit_id: str, *, actual_gpu_h: float, status: str = "complete",
               weights_sha256: str | None = None) -> dict[str, Any]:
        attempt = self.state["attempts"].get(refit_id)
        if not attempt or attempt.get("status") != "active":
            raise B4FBudgetStop(f"refit {refit_id} is not active")
        if weights_sha256 is not None and not _valid_hex64(weights_sha256):
            raise B4FBudgetStop("refit weights_sha256 must be a 64-hex digest")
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
                        "charged_gpu_h": charged, "settled_at": _now_iso(),
                        "weights_sha256": weights_sha256})
        record = {"refit_id": refit_id, "status": status, "actual_gpu_h": actual,
                  "charged_gpu_h": charged, "overrun_clamped": bool(overrun),
                  "charged_gpu_h_total": self.state["charged_gpu_h"],
                  "actual_gpu_h_total": self.state["actual_gpu_h"],
                  "remaining_gpu_h": self.cap_gpu_h - float(self.state["charged_gpu_h"]),
                  "weights_sha256": weights_sha256}
        self.state["units"].append({"refit_id": refit_id, "event": "settled",
                                    "at": _now_iso(), **record})
        self._save()
        d = self._handled_dir()
        if d is not None:
            cp = self._consumption_path(refit_id)
            if not cp.exists():
                raise B4FBudgetStop(
                    f"refit consumption record missing for {refit_id}; ambiguous")
            _atomic_json_durable(self._terminal_path(refit_id), {
                "schema": REFIT_TERMINAL_SCHEMA, "refit_id": refit_id,
                "status": status, "actual_gpu_h": actual, "charged_gpu_h": charged,
                "overrun_clamped": bool(overrun), "weights_sha256": weights_sha256,
                "settled_at": _now_iso(), "terminal": True,
            })
        return record

    def terminal_receipt(self, refit_id: str) -> dict[str, Any] | None:
        if refit_id not in REFIT_IDS:
            return None
        d = self._handled_dir()
        if d is not None and self._terminal_path(refit_id).exists():
            term = _strict_json(self._terminal_path(refit_id),
                                f"refit terminal receipt {refit_id}")
            return dict(term) if isinstance(term, Mapping) else None
        attempt = self.state["attempts"].get(refit_id)
        if attempt and attempt.get("status") not in (None, "active"):
            return {"schema": REFIT_TERMINAL_SCHEMA, "refit_id": refit_id,
                    "status": attempt.get("status"),
                    "actual_gpu_h": attempt.get("actual_gpu_h"),
                    "charged_gpu_h": attempt.get("charged_gpu_h"),
                    "weights_sha256": attempt.get("weights_sha256"),
                    "terminal": True}
        return None

    def snapshot(self) -> dict[str, Any]:
        return dict(self.state)


class B4FAuditGuard:
    """Enforce the audit cap (48 CPU-h), 50 fits/start, 18,200 total, single-use units.

    A durable consumption record (start, seeds, start time, ``consumed: true``)
    is written before each audit.  A record without a terminal receipt is
    refused after restart; malformed/duplicate records refuse admission.  The
    single stage-wide R1-BC-CPU-ADMISSION-RETRY exception applies only when the
    prior consumption record shows zero fits and no label read.
    """

    def __init__(self, state_path: str | Path | None = None, *, cap_cpu_h: float = AUDIT_CAP_CPU_H,
                 consumption_root: str | Path | None = None):
        self.state_path = Path(state_path) if state_path else None
        self.consumption_root = _consumption_root_for(self.state_path, consumption_root, "audit")
        self.cap_cpu_h = float(cap_cpu_h)
        self.state: dict[str, Any] = {
            "schema": AUDIT_SCHEMA, "cap_cpu_h": self.cap_cpu_h,
            "charged_cpu_h": 0.0, "actual_cpu_h": 0.0,
            "fits_used": 0, "units": {}, "events": [],
            "stage_retries_used": 0,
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
            self.state.setdefault("stage_retries_used", 0)

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def _handled_dir(self) -> Path | None:
        return self.consumption_root

    def _prefix(self) -> str:
        return self.state_path.stem if self.state_path is not None else "b4f"

    def _consumption_path(self, unit_id: str) -> Path:
        return self._handled_dir() / (
            f"{self._prefix()}_audit_{unit_id}.consumption.json")

    def _terminal_path(self, unit_id: str) -> Path:
        return self._handled_dir() / (
            f"{self._prefix()}_audit_{unit_id}.terminal.json")

    def _remaining_cpu_h(self) -> float:
        return self.cap_cpu_h - float(self.state["charged_cpu_h"])

    @staticmethod
    def _start_id(unit_id: str) -> str:
        return re.sub(r"__a\d+$", "", str(unit_id))

    @staticmethod
    def _valid_seeds(seeds: Any) -> bool:
        return (isinstance(seeds, list) and len(seeds) == AUDIT_K
                and all(type(s) is int and s > 0 for s in seeds)
                and len(set(seeds)) == len(seeds))

    def _validate_consumption_record(self, unit_id: str) -> dict[str, Any] | None:
        d = self._handled_dir()
        if d is None or not d.exists():
            return None
        if not d.is_dir():
            raise B4FBudgetStop("audit consumption path is not a directory; ambiguous")
        cp, tp = self._consumption_path(unit_id), self._terminal_path(unit_id)
        allowed = {cp.name, tp.name}
        token = f"{self._prefix()}_audit_{unit_id}."
        unexpected = sorted(p.name for p in d.iterdir()
                            if p.name.startswith(token) and p.name not in allowed)
        if unexpected:
            raise B4FBudgetStop(
                f"ambiguous audit consumption records for {unit_id}: {unexpected}")
        if cp.exists():
            rec = _strict_json(cp, f"audit consumption record {unit_id}")
            if (not isinstance(rec, Mapping)
                    or rec.get("schema") != AUDIT_CONSUMPTION_SCHEMA
                    or rec.get("unit_id") != unit_id
                    or rec.get("start_id") != self._start_id(unit_id)
                    or rec.get("consumed") is not True
                    or not _finite_number(rec.get("started_at"))
                    or float(rec.get("started_at")) < 0.0
                    or not self._valid_seeds(rec.get("seeds"))
                    or not isinstance(rec.get("fits_charged", 0), int)
                    or isinstance(rec.get("fits_charged", 0), bool)
                    or int(rec.get("fits_charged", 0)) < 0
                    or not isinstance(rec.get("label_read", False), bool)):
                raise B4FBudgetStop(
                    f"audit consumption record {unit_id} is malformed or ambiguous")
            if tp.exists():
                term = _strict_json(tp, f"audit terminal receipt {unit_id}")
                if (not isinstance(term, Mapping)
                        or term.get("schema") != AUDIT_TERMINAL_SCHEMA
                        or term.get("unit_id") != unit_id
                        or term.get("terminal") is not True
                        or not isinstance(term.get("status"), str)
                        or not isinstance(term.get("fits"), int)
                        or isinstance(term.get("fits"), bool)
                        or int(term.get("fits")) < 0):
                    raise B4FBudgetStop(
                        f"audit terminal receipt {unit_id} is malformed or ambiguous")
                return {"record": dict(rec), "terminal": dict(term)}
            return {"record": dict(rec), "terminal": None}
        if tp.exists():
            raise B4FBudgetStop(
                f"audit terminal receipt {unit_id} exists without consumption record; ambiguous")
        return None

    def _start_units(self, unit_id: str) -> list[tuple[str, Mapping[str, Any]]]:
        start_id = self._start_id(unit_id)
        return [(uid, unit) for uid, unit in self.state["units"].items()
                if self._start_id(uid) == start_id]

    def _start_fits(self, unit_id: str) -> int:
        return sum(len(unit.get("fits") or []) for _uid, unit in self._start_units(unit_id))

    def _disk_audit_units(self) -> list[tuple[str, dict[str, Any]]]:
        """Discover audit consumption/terminal records on disk (state-loss safe)."""
        d = self._handled_dir()
        if d is None or not d.exists():
            return []
        if not d.is_dir():
            raise B4FBudgetStop("audit consumption path is not a directory; ambiguous")
        prefix = f"{self._prefix()}_audit_"
        units: set[str] = set()
        for path in d.iterdir():
            name = path.name
            if not name.startswith(prefix):
                continue
            if name.endswith(".consumption.json"):
                units.add(name[len(prefix):-len(".consumption.json")])
            elif name.endswith(".terminal.json"):
                units.add(name[len(prefix):-len(".terminal.json")])
        out: list[tuple[str, dict[str, Any]]] = []
        for uid in sorted(units):
            info = self._validate_consumption_record(uid)
            if info is not None:
                out.append((uid, info))
        return out

    def _disk_stage_retries_used(self) -> int:
        count = 0
        for uid, _info in self._disk_audit_units():
            m = re.search(r"__a(\d+)$", uid)
            if m and int(m.group(1)) > 1:
                count += 1
        return count

    def _effective_stage_retries_used(self) -> int:
        return max(int(self.state.get("stage_retries_used", 0)), self._disk_stage_retries_used())

    def can_admit_unit(self, unit_id: str) -> dict[str, Any]:
        reserve = (AUDIT_UNIT_CEILING_S + AUDIT_RECOVERY_RESERVE_S) / 3600.0
        if self.state["stopped"]:
            return {"admit": False, "reason": self.state["stop_reason"], "remaining_cpu_h": self._remaining_cpu_h()}
        if unit_id in self.state["units"]:
            return {"admit": False, "reason": "audit_unit_already_consumed", "remaining_cpu_h": self._remaining_cpu_h()}
        prior = self._start_units(unit_id)
        if prior:
            if self._effective_stage_retries_used() >= 1:
                return {"admit": False, "reason": "audit_stage_retry_allowance_exhausted",
                        "remaining_cpu_h": self._remaining_cpu_h()}
            if any(len(u.get("fits") or []) > 0 for _uid, u in prior):
                return {"admit": False, "reason": "audit_start_already_has_fits",
                        "remaining_cpu_h": self._remaining_cpu_h()}
            if any(u.get("status") not in (None, "active", "environment_refusal")
                   for _uid, u in prior):
                return {"admit": False, "reason": "audit_retry_requires_environment_refusal",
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

    def admit_unit(self, unit_id: str, now: float, *, seeds: list[int] | tuple[int, ...] | None = None) -> dict[str, Any]:
        if self.state_path is None or self.consumption_root is None:
            raise B4FBudgetStop(
                "audit admission requires durable guard state and consumption roots")
        if seeds is None or not self._valid_seeds(list(seeds)):
            raise B4FBudgetStop(
                f"audit admission requires {AUDIT_K} distinct positive seeds")
        for disk_uid, disk_info in self._disk_audit_units():
            if disk_info["terminal"] is None:
                raise B4FBudgetStop(
                    f"audit consumption record for {disk_uid} has no terminal receipt; refuse")
        decision = self.can_admit_unit(unit_id)
        if not decision["admit"]:
            if decision["reason"] in ("insufficient_audit_reserve", "audit_fits_per_start_reached",
                                      "audit_start_already_has_fits",
                                      "audit_retry_allowance_exhausted") and not self.state["stopped"]:
                self.state["stopped"] = True
                self.state["stop_reason"] = "audit_stop_fit_count_cap" if "fit" in decision["reason"] else "audit_stop_before_admission"
                self._save()
            raise B4FBudgetStop(f"audit unit {unit_id} refused: {decision['reason']}")
        existing = self._validate_consumption_record(unit_id)
        if existing is not None:
            if existing["terminal"] is None:
                raise B4FBudgetStop(
                    f"audit unit {unit_id} has a consumption record without a terminal receipt; refuse")
            raise B4FBudgetStop(f"audit unit {unit_id} is a consumed single-use unit; no repeat")
        prior = self._start_units(unit_id)
        for uid, _unit in self.state["units"].items():
            if self._validate_consumption_record(uid) is None:
                raise B4FBudgetStop(
                    f"audit state has {uid} without consumption record; ambiguous")
        if prior:
            if self._effective_stage_retries_used() >= 1:
                raise B4FBudgetStop(
                    "audit retry refused: stage-wide retry allowance already used")
            for uid, _unit in prior:
                prior_rec = self._validate_consumption_record(uid)
                if prior_rec is None:
                    raise B4FBudgetStop(
                        f"prior audit attempt {uid} lacks a consumption record; ambiguous")
                if prior_rec["terminal"] is None:
                    raise B4FBudgetStop(
                        f"prior audit attempt {uid} consumption record has no terminal receipt")
                rec = prior_rec["record"]
                term = prior_rec["terminal"]
                if int(rec.get("fits_charged", 0)) > 0 or rec.get("label_read") is True:
                    raise B4FBudgetStop(
                        f"audit retry refused: prior attempt {uid} already consumed a fit/label read")
                if term.get("status") != "environment_refusal" or int(term.get("fits", 0)) > 0:
                    raise B4FBudgetStop(
                        f"audit retry refused: prior attempt {uid} is not a proven environment refusal")
                if _unit.get("status") != "environment_refusal":
                    raise B4FBudgetStop(
                        f"audit retry refused: prior attempt {uid} is not a proven environment refusal")
        seeds_value = list(seeds)
        d = self._handled_dir()
        if d is None:
            raise B4FBudgetStop("audit consumption root is required")
        d.mkdir(parents=True, exist_ok=True)
        record_path = self._consumption_path(unit_id)
        _atomic_json_durable(record_path, {
            "schema": AUDIT_CONSUMPTION_SCHEMA, "unit_id": unit_id,
            "start_id": self._start_id(unit_id), "seeds": seeds_value,
            "started_at": float(now), "started_utc": utc(now),
            "consumed": True, "fits_charged": 0, "label_read": False,
        })
        if prior:
            self.state["stage_retries_used"] = self._effective_stage_retries_used() + 1
        self.state["units"][unit_id] = {"started_at": float(now), "fits": [], "status": "active",
                                        "start_id": self._start_id(unit_id),
                                        "seeds": seeds_value,
                                        "consumption_record": str(record_path)}
        self.state["events"].append({"at": _now_iso(), "event": "unit_admitted",
                                     "unit_id": unit_id, "start_id": self._start_id(unit_id),
                                     "remaining_cpu_h": decision["remaining_cpu_h"],
                                     "start_fits_used": self._start_fits(unit_id)})
        self._save()
        return {**decision, "consumption_record": str(record_path)}

    def _update_consumption_record(self, unit_id: str, *, fits_charged: int,
                                   label_read: bool) -> None:
        d = self._handled_dir()
        if d is None:
            return
        cp = self._consumption_path(unit_id)
        existing = self._validate_consumption_record(unit_id)
        if existing is None:
            raise B4FBudgetStop(
                f"audit consumption record missing for {unit_id}; ambiguous")
        rec = dict(existing["record"])
        rec["fits_charged"] = int(fits_charged)
        rec["label_read"] = bool(label_read)
        _atomic_json_durable(cp, rec)

    def _record_fit(self, unit_id: str, unit: dict[str, Any], seconds: float, charged_s: float,
                    overrun: bool) -> dict[str, Any]:
        """Charge one fit that ran (actual CPU always recorded; the charge is clamped at the cap)."""
        self.state["charged_cpu_h"] = float(self.state["charged_cpu_h"]) + charged_s / 3600.0
        self.state["actual_cpu_h"] = float(self.state["actual_cpu_h"]) + seconds / 3600.0
        self.state["fits_used"] = int(self.state["fits_used"]) + 1
        fit = {"fit_index": len(unit["fits"]), "cpu_seconds": seconds,
               "charged_cpu_seconds": charged_s, "overrun_clamped": bool(overrun)}
        unit["fits"].append(fit)
        self._save()
        self._update_consumption_record(
            unit_id, fits_charged=int(self.state["fits_used"]), label_read=True)
        return fit

    def charge_fit(self, unit_id: str, *, cpu_seconds: float) -> dict[str, Any]:
        unit = self.state["units"].get(unit_id)
        if not unit or unit.get("status") != "active":
            raise B4FBudgetStop(f"audit unit {unit_id} is not active")
        if self.state.get("stopped"):
            # add. 130 C6: after any audit STOP (e.g. the CPU-cap overrun) no later fit is admitted or
            # charged; before add. 130 later fits were charged min(seconds, 0) = 0 (an undercount).
            raise B4FBudgetStop(f"audit guard stopped ({self.state.get('stop_reason')}); fit refused")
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
            # add. 130 C6: the fit that crossed the cap is recorded (actual CPU kept, charge clamped), the
            # STOP is durable, and the caller is stopped at once: the audit ends here.
            self._record_fit(unit_id, unit, seconds, charged_s, True)
            raise B4FBudgetStop("audit CPU cap overrun; audit stopped")
        fit = self._record_fit(unit_id, unit, seconds, charged_s, False)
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
        d = self._handled_dir()
        if d is not None:
            cp = self._consumption_path(unit_id)
            if not cp.exists():
                raise B4FBudgetStop(
                    f"audit consumption record missing for {unit_id}; ambiguous")
            _atomic_json_durable(self._terminal_path(unit_id), {
                "schema": AUDIT_TERMINAL_SCHEMA, "unit_id": unit_id,
                "start_id": self._start_id(unit_id), "status": status,
                "fits": len(unit["fits"]), "terminal": True,
                "settled_at": _now_iso(),
            })
        return record

    def terminal_receipt(self, unit_id: str) -> dict[str, Any] | None:
        d = self._handled_dir()
        if d is not None and self._terminal_path(unit_id).exists():
            term = _strict_json(self._terminal_path(unit_id),
                                f"audit terminal receipt {unit_id}")
            return dict(term) if isinstance(term, Mapping) else None
        unit = self.state["units"].get(unit_id)
        if unit and unit.get("status") not in (None, "active"):
            return {"schema": AUDIT_TERMINAL_SCHEMA, "unit_id": unit_id,
                    "start_id": self._start_id(unit_id), "status": unit.get("status"),
                    "fits": len(unit.get("fits") or []), "terminal": True}
        return None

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


class B4FLoadedWeightGate:
    """Pre-campaign loaded-weight gate for order 0 (separate from blind checkpoint).

    Checks, before any order-0 campaign: both deployed weight digests are
    published; K and P digests are distinct; each matches its own terminal refit
    receipt, its arm model pin and the policy routing table.  Any failure
    persists a STOP before any exposure.  The gate inspects only weight/pin and
    routing fields; it never reads a campaign outcome and is not the blind
    post-four-campaign technical checkpoint.
    """

    def __init__(self, state_path: str | Path | None = None):
        self.state_path = Path(state_path) if state_path else None
        self.state: dict[str, Any] = {
            "schema": WEIGHT_GATE_SCHEMA, "passed": False, "stopped": False,
            "stop_reason": None, "events": [], "last_result": None,
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != WEIGHT_GATE_SCHEMA:
                raise ValueError("weight gate schema differs")
            self.state = loaded

    def _save(self) -> None:
        if self.state_path:
            _atomic_json_durable(self.state_path, self.state)

    def _fail(self, reason: str) -> None:
        self.state["stopped"] = True
        self.state["passed"] = False
        self.state["stop_reason"] = str(reason)
        self.state["events"].append(
            {"at": _now_iso(), "event": "weight_gate_stop", "reason": str(reason)})
        self._save()
        raise B4FWeightGateStop(str(reason))

    def check_order_zero(self, *, roster_row: Mapping[str, Any] | None = None,
                         arm_pins: Mapping[str, Any] | None = None,
                         refit_receipts: Mapping[str, Any] | None = None,
                         routing_table: Mapping[str, Any] | None = None,
                         published_digests: Mapping[str, Any] | None = None,
                         now: float | None = None) -> dict[str, Any]:
        if self.state_path is None:
            self._fail("loaded-weight gate durable state path is required")
        if self.state.get("stopped"):
            raise B4FWeightGateStop(
                self.state.get("stop_reason") or "weight_gate_stopped")
        try:
            if (not isinstance(roster_row, Mapping)
                    or type(roster_row.get("order")) is not int
                    or roster_row.get("order") != 0):
                self._fail("loaded-weight gate applies only to the order-0 start with an integer order 0")
            if not isinstance(arm_pins, Mapping) or not {"K", "P"} <= set(arm_pins):
                self._fail("arm_pins must contain K and P")
            if not isinstance(refit_receipts, Mapping):
                self._fail("refit_receipts must be a mapping")
            if not isinstance(routing_table, Mapping):
                self._fail("routing_table must be a mapping")
            if not isinstance(published_digests, Mapping):
                self._fail("published_digests must be a mapping")
            routes = (routing_table.get("routing")
                      if isinstance(routing_table.get("routing"), Mapping)
                      else routing_table)
            if not isinstance(routes, Mapping):
                self._fail("routing_table must contain routing entries")
            digests: dict[str, str] = {}
            for arm, source in (("K", "refit_K"), ("P", "refit_P")):
                arm_pin = arm_pins.get(arm)
                model = arm_pin.get("model") if isinstance(arm_pin, Mapping) else None
                pin_sha = model.get("sha256") if isinstance(model, Mapping) else None
                if not _valid_hex64(pin_sha):
                    self._fail(f"arm_pins.{arm}.model.sha256 missing or invalid")
                receipt = refit_receipts.get(arm)
                if not isinstance(receipt, Mapping):
                    self._fail(f"refit receipt for {arm} missing")
                if receipt.get("terminal") is not True:
                    self._fail(f"refit receipt for {arm} is not a terminal receipt")
                if receipt.get("status") != "complete":
                    self._fail(f"refit receipt for {arm} status must be complete")
                rec_sha = receipt.get("weights_sha256")
                if not _valid_hex64(rec_sha):
                    self._fail(f"refit receipt for {arm} lacks a valid weights_sha256")
                if rec_sha != pin_sha:
                    self._fail(f"{arm} loaded weight digest differs from its arm pin")
                route = routes.get(arm)
                if not isinstance(route, Mapping):
                    self._fail(f"routing table lacks arm {arm}")
                route_model = route.get("deployed_model")
                route_sha = (route_model.get("sha256")
                             if isinstance(route_model, Mapping) else None)
                if not _valid_hex64(route_sha) or route_sha != rec_sha:
                    self._fail(f"{arm} routing table digest differs from its refit receipt")
                if route.get("model_source") != source:
                    self._fail(f"{arm} routing table model_source must be {source}")
                if route.get("channel") != "kev_sidecar":
                    self._fail(f"{arm} routing table channel must be kev_sidecar")
                pub = published_digests.get(arm)
                if not isinstance(pub, Mapping):
                    self._fail(f"published digest for {arm} must be a mapping")
                if pub.get("published") is not True:
                    self._fail(f"{arm} weight digest is not marked published")
                if not _valid_hex64(pub.get("sha256")) or pub.get("sha256") != rec_sha:
                    self._fail(f"{arm} published weight digest differs from its refit receipt")
                digests[arm] = rec_sha
            if digests["K"] == digests["P"]:
                self._fail("deployed K and P weight digests are identical")
            ik = (routes.get("K") or {}).get("identity_sha256")
            ip = (routes.get("P") or {}).get("identity_sha256")
            if not _valid_hex64(ik) or not _valid_hex64(ip):
                self._fail("routing table K and P policy identity_sha256 digests must be valid 64-hex")
            if ik == ip:
                self._fail("routing table K and P policy identities coincide")
            result = {
                "schema": WEIGHT_GATE_SCHEMA,
                "checked": True, "passed": True, "order_zero": True,
                "separate_from_blind_checkpoint": True, "blind_checkpoint": False,
                "start_campaign_id": roster_row.get("campaign_id"),
                "digests": digests, "published": True, "K_ne_P": True,
                "refit_receipts_match": True, "routing_table_matches": True,
                "checked_utc": _now_iso(),
                "checked_epoch": float(now) if now is not None else time.time(),
            }
            self.state["passed"] = True
            self.state["stopped"] = False
            self.state["stop_reason"] = None
            self.state["last_result"] = result
            self.state["events"].append(
                {"at": _now_iso(), "event": "weight_gate_passed", "digests": digests})
            self._save()
            return result
        except B4FWeightGateStop:
            raise
        except Exception as exc:
            self._fail(f"weight gate invalid input: {type(exc).__name__}: {exc}")
            raise

    def snapshot(self) -> dict[str, Any]:
        return dict(self.state)
