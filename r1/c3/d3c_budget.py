"""D.3c hard 128 GPU-h admission guard and held-card-second watchdog (compute -76 addendum 9).

This is a synthetic-testable wrapper boundary outside the cleared production driver. It does
not launch, kill or drive a unit itself: callers pass a ``stop_hook`` that performs the bounded
controlled release/STOP of the current unit (within the 60 s per-host release bound) and records
its evidence. The guard preserves interrupted evidence and never assigns a scientific outcome to
an interrupted unit.

Constants are from the cleared 19 Dec budget record (research main d4f06c705 / a3eec36b7):
stress search 133.74 GPU-h + stress both-held distinct audits 33.864213 GPU-h over 36 starts;
recovery reserve R = U_max (one worst-case unit); both-host release reserve H = 2 x 60 s.
"""
from __future__ import annotations

import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

CAP_GPU_H = 128.0
STARTS_TOTAL = 36
STRESS_SEARCH_GPU_H = 133.74
STRESS_AUDITS_BOTH_HELD_GPU_H = 33.864213
U_MAX_GPU_H = (STRESS_SEARCH_GPU_H + STRESS_AUDITS_BOTH_HELD_GPU_H) / STARTS_TOTAL
CENTRAL_BOTH_HELD_GPU_H = 111.5442
R_GPU_H = U_MAX_GPU_H  # recovery reserve: exactly one worst-case affected/recovery unit
RELEASE_BOUND_SECONDS = 60
BOTH_HOSTS = 2
H_GPU_H = BOTH_HOSTS * RELEASE_BOUND_SECONDS / 3600.0
ADMIT_RESERVE_GPU_H = U_MAX_GPU_H + R_GPU_H + H_GPU_H
UNIT_DEADLINE_CARD_SECONDS = U_MAX_GPU_H * 3600.0
RELEASE_RESERVE_CARD_SECONDS = H_GPU_H * 3600.0
TELEMETRY_MAX_GAP_S = 30.0
SCHEMA = "d3c_budget_guard/v1"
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


class D3CBudgetGuard:
    """Refuse admission unless B = CAP - S - Q >= U_max + R + H; watch held card-seconds."""

    def __init__(self, state_path: str | Path | None = None, *, cap_gpu_h: float = CAP_GPU_H):
        self.state_path = Path(state_path) if state_path else None
        self.cap_gpu_h = float(cap_gpu_h)
        self.state: dict[str, Any] = {
            "schema": SCHEMA,
            "cap_gpu_h": self.cap_gpu_h,
            "spent_card_seconds": 0.0,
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
                "release_bound_seconds_per_host": RELEASE_BOUND_SECONDS,
                "both_hosts": BOTH_HOSTS,
            },
        }
        if self.state_path and self.state_path.exists():
            loaded = json.loads(self.state_path.read_text())
            if loaded.get("schema") != SCHEMA:
                raise ValueError("budget state schema differs")
            self.state = loaded

    @property
    def spent_gpu_h(self) -> float:
        return self.state["spent_card_seconds"] / 3600.0

    @property
    def balance_gpu_h(self) -> float:
        """B = CAP - S - Q; uncertain consumption already counts in S."""
        return self.cap_gpu_h - self.spent_gpu_h - float(self.state["outstanding_reserved_gpu_h"])

    def _event(self, kind: str, **fields: Any) -> None:
        self.state["events"].append({"at": _now_iso(), "event": kind, **fields})
        self._save()

    def _save(self) -> None:
        if self.state_path:
            _atomic_json(self.state_path, self.state)

    def can_admit(self, projected_gpu_h: float = U_MAX_GPU_H) -> dict[str, Any]:
        if float(projected_gpu_h) > U_MAX_GPU_H + 1e-12:
            return {"admit": False, "reason": "projected_cost_exceeds_U_max", "balance_gpu_h": self.balance_gpu_h}
        if self.state["stopped"]:
            return {"admit": False, "reason": self.state["stop_reason"], "balance_gpu_h": self.balance_gpu_h}
        ok = self.balance_gpu_h + 1e-12 >= ADMIT_RESERVE_GPU_H
        return {"admit": bool(ok), "reason": "ok" if ok else "insufficient_balance_for_U_max_R_H",
                "balance_gpu_h": self.balance_gpu_h, "required_gpu_h": ADMIT_RESERVE_GPU_H}

    def admit(self, unit_id: str, held_cards: list[str], now: float, *,
              projected_gpu_h: float = U_MAX_GPU_H, evidence: Mapping[str, Any] | None = None) -> dict[str, Any]:
        decision = self.can_admit(projected_gpu_h)
        if not decision["admit"]:
            if not self.state["stopped"] and decision["reason"] == "insufficient_balance_for_U_max_R_H":
                self.state["stopped"] = True
                self.state["stop_reason"] = "budget_stop_before_admission"
                self._event("budget_stop_before_admission", balance_gpu_h=self.balance_gpu_h,
                            required_gpu_h=ADMIT_RESERVE_GPU_H, candidate_unit=unit_id)
            raise BudgetStop(f"cannot admit {unit_id}: {decision['reason']}")
        if self.state["active"] is not None:
            raise BudgetStop("another unit is active")
        if not unit_id or not held_cards:
            raise ValueError("unit_id and held_cards are required")
        active = {
            "unit_id": str(unit_id), "held_cards": list(held_cards), "started_at": float(now),
            "last_telemetry_at": None, "observed_card_seconds": 0.0, "uncertain": False,
            "evidence": dict(evidence or {}), "deadline_triggered": False, "stop_hook_called": False,
        }
        self.state["active"] = active
        self.state["outstanding_reserved_gpu_h"] = U_MAX_GPU_H
        self._event("admitted", unit_id=unit_id, balance_before_gpu_h=decision["balance_gpu_h"],
                    reserved_gpu_h=U_MAX_GPU_H, held_cards=list(held_cards))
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
            last = active.get("last_telemetry_at")
            if invalid:
                # Untrusted earlier telemetry: count full elapsed wall time conservatively.
                conservative = cards * elapsed_wall
            elif last is None:
                conservative = cards * elapsed_wall
                uncertain = True
            else:
                last_val = _as_finite_float(last)
                if last_val is None or last_val < started or last_val > now_val:
                    # Future/backward telemetry must not suppress the hard deadline.
                    invalid = True
                    active["telemetry_invalid"] = True
                    outstanding = cards * elapsed_wall
                    conservative = outstanding
                    uncertain = True
                else:
                    gap = max(0.0, now_val - last_val)
                    if gap > TELEMETRY_MAX_GAP_S:
                        uncertain = True
                    conservative = observed + cards * gap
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
                          or actual is None or actual < 0.0)
        if base_uncertain:
            # Uncertain consumption counts as spent: charge at least the full worst-case unit.
            charged = max(float(active["observed_card_seconds"]),
                          UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS)
        else:
            charged = actual
        if not math.isfinite(charged) or charged < 0.0:
            charged = UNIT_DEADLINE_CARD_SECONDS + RELEASE_RESERVE_CARD_SECONDS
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
        self.state["outstanding_reserved_gpu_h"] = 0.0
        self.state["active"] = None
        self.state["units"].append(record)
        self._event("settled", unit_id=unit_id, status=status, charged_gpu_h=record["charged_gpu_h"],
                    uncertain=uncertain, spent_gpu_h=self.spent_gpu_h, balance_gpu_h=self.balance_gpu_h,
                    overrun_clamped=bool(overrun),
                    scientific_outcome_assigned=record["scientific_outcome_assigned"])
        return dict(record)

    def snapshot(self) -> dict[str, Any]:
        return {
            "cap_gpu_h": self.cap_gpu_h, "spent_gpu_h": self.spent_gpu_h,
            "balance_gpu_h": self.balance_gpu_h,
            "outstanding_reserved_gpu_h": self.state["outstanding_reserved_gpu_h"],
            "stopped": self.state["stopped"], "stop_reason": self.state["stop_reason"],
            "units": list(self.state["units"]), "active": self.state["active"],
        }
