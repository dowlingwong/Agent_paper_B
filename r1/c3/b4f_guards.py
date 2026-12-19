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
RELEASE_AFTER_DETECTION_BOUND_SECONDS = 55.0
RELEASE_BOUND_SECONDS = DETECTION_LATENCY_S + RELEASE_AFTER_DETECTION_BOUND_SECONDS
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
        try:
            result = self.primary_release(self.unit_id, "independent_deadman_lease_expiry")
        except Exception as exc:  # pragma: no cover - exercised by fault tests
            errors.append(f"primary_release_failed: {type(exc).__name__}: {exc}")
        primary_ok = not errors and not (isinstance(result, Mapping) and result.get("released") is False)
        if not primary_ok and self.fallback_release is not None:
            try:
                fallback_result = self.fallback_release(self.unit_id, "independent_deadman_lease_expiry")
                errors.append("used_fallback_release")
                result = fallback_result
                primary_ok = not (isinstance(fallback_result, Mapping) and fallback_result.get("released") is False)
            except Exception as exc:
                errors.append(f"fallback_release_failed: {type(exc).__name__}: {exc}")
        elif not primary_ok:
            errors.append("no_fallback_release_configured")
        self.released = bool(primary_ok)
        self.result = {
            "schema": DEADMAN_SCHEMA,
            "unit_id": self.unit_id, "hosts": list(self.hosts),
            "detected_after_s": silence, "detection_latency_s": self.detection_latency_s,
            "release_bound_s": self.release_bound_s,
            "worst_case_extra_card_seconds": len(self.hosts) * (self.detection_latency_s + self.release_bound_s),
            "released": self.released, "release_result": result,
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
            "worst_case_extra_card_seconds": len(self.hosts) * (self.detection_latency_s + self.release_bound_s),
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
                          further_attempt: bool = True) -> dict[str, Any]:
        retained_b = max(0, int(retained_bytes))
        retained_e = max(0, int(retained_entries))
        free_b = int(free_bytes)
        free_e = int(free_entries)
        required_b = retained_b + ATTEMPT_WORST_CASE_BYTES + HOST_MARGIN_BYTES
        required_e = retained_e + ATTEMPT_WORST_CASE_ENTRIES
        allow = bool(free_b >= required_b and free_e >= required_e)
        event = {
            "at": _now_iso(), "event": "pre_attempt_space_check", "attempt_id": str(attempt_id),
            "host": str(host), "further_attempt": bool(further_attempt),
            "free_bytes": free_b, "free_entries": free_e,
            "retained_bytes": retained_b, "retained_entries": retained_e,
            "attempt_worst_case_bytes": ATTEMPT_WORST_CASE_BYTES,
            "attempt_worst_case_entries": ATTEMPT_WORST_CASE_ENTRIES,
            "host_margin_bytes": HOST_MARGIN_BYTES,
            "required_free_bytes": required_b, "required_free_entries": required_e,
            "allow": allow,
        }
        self.state["events"].append(event)
        if not allow:
            self.state["stopped"] = True
            self.state["stop_reason"] = "storage_stop_pre_attempt_space"
        self._save()
        return {"allow": allow, "required_free_bytes": required_b,
                "required_free_entries": required_e, "event": event}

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
            "uncertain_card_seconds": 0.0,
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
                "release_bound_seconds": RELEASE_BOUND_SECONDS,
                "detection_latency_s": DETECTION_LATENCY_S,
                "held_cards": HELD_CARDS,
            },
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != BUDGET_SCHEMA:
                raise ValueError("budget state schema differs")
            self.state = loaded

    @property
    def spent_gpu_h(self) -> float:
        return self.state["spent_card_seconds"] / 3600.0

    @property
    def actual_spent_gpu_h(self) -> float:
        return float(self.state.get("actual_spent_card_seconds", 0.0)) / 3600.0

    @property
    def balance_gpu_h(self) -> float:
        return self.cap_gpu_h - self.spent_gpu_h - float(self.state["outstanding_reserved_gpu_h"])

    def _event(self, kind: str, **fields: Any) -> None:
        self.state["events"].append({"at": _now_iso(), "event": kind, **fields})
        self._save()

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def can_admit(self, projected_gpu_h: float = U_MAX_GPU_H) -> dict[str, Any]:
        if float(projected_gpu_h) > U_MAX_GPU_H + 1e-12:
            return {"admit": False, "reason": "projected_cost_exceeds_U_max",
                    "balance_gpu_h": self.balance_gpu_h}
        if self.state["stopped"]:
            return {"admit": False, "reason": self.state["stop_reason"],
                    "balance_gpu_h": self.balance_gpu_h}
        ok = self.balance_gpu_h + 1e-12 >= ADMIT_RESERVE_GPU_H
        return {"admit": bool(ok), "reason": "ok" if ok else "insufficient_balance_for_U_max_R_H",
                "balance_gpu_h": self.balance_gpu_h, "required_gpu_h": ADMIT_RESERVE_GPU_H}

    def admit(self, unit_id: str, held_cards: list[str], now: float, *,
              projected_gpu_h: float = U_MAX_GPU_H,
              evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        decision = self.can_admit(projected_gpu_h)
        if not decision["admit"]:
            if not self.state["stopped"] and decision["reason"] == "insufficient_balance_for_U_max_R_H":
                self.state["stopped"] = True
                self.state["stop_reason"] = "budget_stop_before_admission"
                self._event("budget_stop_before_admission", balance_gpu_h=self.balance_gpu_h,
                            required_gpu_h=ADMIT_RESERVE_GPU_H, candidate_unit=unit_id)
            raise B4FBudgetStop(f"cannot admit {unit_id}: {decision['reason']}")
        if self.state["active"] is not None:
            raise B4FBudgetStop("another unit is active")
        if not unit_id or not held_cards:
            raise ValueError("unit_id and held_cards are required")
        if len(held_cards) != HELD_CARDS:
            raise ValueError(f"§4F binds exactly {HELD_CARDS} held card per unit, got {len(held_cards)}")
        active = {
            "unit_id": str(unit_id), "held_cards": list(held_cards), "started_at": float(now),
            "last_telemetry_at": None, "observed_card_seconds": 0.0, "uncertain": False,
            "evidence": dict(evidence or {}), "deadline_triggered": False, "stop_hook_called": False,
        }
        self.state["active"] = active
        self.state["outstanding_reserved_gpu_h"] = U_MAX_GPU_H
        if self.deadman_primary_release is not None:
            now_float = float(now)
            clock_offset = self.clock() - now_float

            def deadman_clock(offset: float = clock_offset) -> float:
                return self.clock() - offset

            self.deadman = DeadmanLeaseRelease(
                unit_id, list(held_cards), primary_release=self.deadman_primary_release,
                fallback_release=self.deadman_fallback_release,
                poll_interval_s=self.deadman_poll_interval_s, clock=deadman_clock)
            self.deadman.arm(now_float)
            # Arm alone does not release a stalled unit: the independent poller must run.
            self.deadman.start()
        self._event("admitted", unit_id=unit_id, balance_before_gpu_h=decision["balance_gpu_h"],
                    reserved_gpu_h=U_MAX_GPU_H, held_cards=list(held_cards),
                    deadman_started=bool(self.deadman is not None))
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
