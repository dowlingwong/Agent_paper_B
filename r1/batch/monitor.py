"""Independent batch monitor.

One tick reconciles every live unit against the adapter, verifies completed
units, freezes on an exception, and only then refills free lanes from the
manifest roster in order.  The monitor is a process, not an LLM timer: run it
with ``--loop`` (60 s default) on the authorised host.

Safety invariant: an intent is durably recorded before ``submit`` is called and
a submitted remote name is never submitted a second time.  An intent whose
acknowledgement was lost is *unknown* until the adapter is queried by its stable
name; it is reconciled in place, never re-dispatched, until two independent
absence checks pass.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable

from . import adapter as adapters
from . import interop
from . import manifest as manifest_mod
from . import receipts
from .ledger import Fenced, Ledger, LedgerError, unit_key
from .policy import BatchStop, check_accounting
from .util import iso, parse_utc, utcnow

STATUS_ABSENT_CHECKS = 2
# A refusal that can clear on its own (a busy GPU lane, a temporarily failed
# host probe) may block for at most this many consecutive refills; after that
# the stage freezes instead of looping silently forever (I1).
TRANSIENT_BLOCK_TICKS = 5


@dataclass
class TickResult:
    checked: int = 0
    submitted: int = 0
    completed: int = 0
    verified: int = 0
    blocked: int = 0
    frozen: str | None = None
    active: int = 0

    def as_dict(self) -> dict:
        return {
            "checked": self.checked,
            "submitted": self.submitted,
            "completed": self.completed,
            "verified": self.verified,
            "blocked": self.blocked,
            "frozen": self.frozen,
            "active": self.active,
        }


class Monitor:
    def __init__(
        self,
        manifest: manifest_mod.StageManifest,
        adapter: adapters.Adapter,
        ledger: Ledger,
        *,
        owner: str,
        host: str | None = None,
        charge_probe: Callable[[dict, adapters.RemoteStatus], dict | None] | None = None,
        gpu_probe: Callable[[str], bool] | None = None,
        occupancy_probe: Callable[[str], bool] | None = None,
        absence_grace_s: float = 0.0,
        required_artifacts: tuple[str, ...] = (),
        expected_pins: dict | None = None,
        local_manifest: Any = None,
        local_validator: Callable[[Any, Any, Any], Any] | None = None,
        pilot_replay: Any = None,
        clock: Callable[[], Any] = utcnow,
    ) -> None:
        self.manifest = manifest
        self.adapter = adapter
        self.ledger = ledger
        self.owner = owner
        self.host = host
        self.charge_probe = charge_probe
        self.gpu_probe = gpu_probe
        self.occupancy_probe = occupancy_probe
        self.absence_grace_s = absence_grace_s
        self.required_artifacts = required_artifacts
        self.expected_pins = expected_pins
        self.local_manifest = local_manifest
        self.local_validator = local_validator
        self.pilot_replay = pilot_replay
        self.clock = clock
        self.run_root = Path(manifest.host["run_root"])
        self._last_tick_utc = 0.0

    # ------------------------------------------------------------------ names
    def key_for(self, root: manifest_mod.Root) -> str:
        return unit_key(self.manifest.stage_digest, root.root_id, root.arm, root.repeat, root.seed)

    def remote_name(self, key: str, attempt: int) -> str:
        return f"b{self.manifest.stage_digest[:8]}-{key[:12]}-a{attempt:02d}"

    def run_dir(self, name: str) -> Path:
        return self.run_root / name

    def _pilot(self) -> bool:
        scope = self.local_manifest.data["scope"] if self.local_manifest is not None else {}
        return (scope.get("stage_type") == "paper_b_t0_budget_pilot"
                or self.manifest.authorization.get("authorization_row") == "R1-B-BUDGET-PILOT-P")

    def _pilot_check(self, **kwargs):
        self.ledger.assert_writer()
        try:
            result = self.pilot_replay.verify(self, **kwargs)
        except Fenced:
            raise
        except Exception as exc:
            # Never include private checker inputs or traces in a ledger error.
            self.ledger.freeze(f"pilot {next(iter(kwargs))} refused ({type(exc).__name__})", by="monitor")
            return False, None
        self.ledger.assert_writer()
        return True, result

    def _local_binding_problem(self) -> str | None:
        carried = [root for root in self.manifest.roots if root.local is not None]
        if not carried:
            return None
        if self.local_manifest is None:
            return "Local-carried Compute manifest has no accepted Local manifest"
        local = self.local_manifest
        if self.manifest.stage_id != local.data["stage_id"] or self.manifest.stage_digest != local.stage_digest:
            return "Local/Compute stage identity differs"
        if self.manifest.pins != local.data["pins"]:
            return "Local/Compute pins differ"
        auth = self.manifest.authorization
        scope = local.data["scope"]
        if auth.get("note_path") != scope["approved_note_path"] or \
                auth.get("note_sha256") != scope["approved_note_sha256"] or \
                auth.get("authorization_row") != scope["authorization_row"]:
            return "Local/Compute authorization note, hash or row differs"
        if len(self.manifest.roots) != len(local.roots):
            return "Local/Compute root counts differ"
        for compute_root, local_root in zip(self.manifest.roots, local.roots):
            if compute_root.root_id != local_root["root_id"] or compute_root.task != local_root["task"]:
                return "Local/Compute root order or task differs"
            if compute_root.local != local_root:
                return f"Local/Compute root payload differs for {local_root['root_id']}"
            if tuple(compute_root.arms) != tuple(local_root["arms"]):
                return f"Local/Compute arm roster differs for {local_root['root_id']}"
        if self.manifest.batch_size != local.data["batch"]["size"] or \
                list(self.manifest.batch_boundaries) != local.data["batch"]["boundaries"] or \
                self.manifest.concurrency != local.data["batch"]["concurrency"]:
            return "Local/Compute batch policy differs"
        policy = local.data["retry"]
        expected_allowlist = policy["allowlist"] if policy["permission"] == "one_infrastructure_retry" else []
        if self.manifest.retry.get("max_per_unit") != policy["max_attempts"] - 1 or \
                self.manifest.retry.get("allowlist") != expected_allowlist or \
                self.manifest.retry.get("streak_limit") != policy["distinct_root_streak"]:
            return "Local/Compute retry policy differs"
        return None

    # ------------------------------------------------------------------- tick
    def run_once(self, *, release_after: bool = False) -> TickResult:
        self.ledger.acquire(self.owner, self.host)
        result = TickResult()
        try:
            if self._pilot():
                from r1.c3.budget_pilot_replay import SyntheticReplay
                from .policy import validate_receipt
                if (type(self.adapter) is not adapters.SyntheticAdapter
                        or self.manifest.host["kind"] != "synthetic"
                        or type(self.pilot_replay) is not SyntheticReplay
                        or self.local_validator is not validate_receipt
                        or self.charge_probe is None):
                    result.frozen = "pilot dispatch disabled outside checked synthetic replay"
                    self.ledger.freeze(result.frozen, by="monitor")
                    return result
            override = os.environ.get("BATCH_GPU_HOURS")
            if override not in (None, "") and any(root.gpu_uuid for root in self.manifest.roots):
                # C4: BATCH_GPU_HOURS replaces the wrapper's measured device
                # time.  A GPU stage must run with it unset; refuse before any
                # submission so a pilot cannot accidentally book env values.
                reason = (
                    f"BATCH_GPU_HOURS={override!r} is set for a GPU stage: an environment "
                    "override replaces measured GPU hours; unset it before the pilot"
                )
                self.ledger.freeze(reason, by="monitor")
                result.frozen = reason
                return result
            if self.local_validator is None and any(root.local is not None for root in self.manifest.roots):
                # B1: a Local-carried unit must never be verified by Compute
                # alone.  Refuse before any submission rather than silently
                # accepting the process-level receipt as the whole receipt.
                reason = "Local-carried stage requires Local's independent validator"
                self.ledger.freeze(reason, by="monitor")
                result.frozen = reason
                return result
            binding_problem = self._local_binding_problem()
            if binding_problem is not None:
                reason = f"Local/Compute manifest binding refused: {binding_problem}"
                self.ledger.freeze(reason, by="monitor")
                result.frozen = reason
                return result
            state = self.ledger.state()
            try:
                self.ledger.init_stage(
                    self.manifest.stage_id,
                    self.manifest.stage_digest,
                    self.manifest.body_digest,
                )
            except LedgerError as exc:
                self.ledger.freeze(f"stage binding refused: {exc}", unit=None, by="monitor")
                frozen = self.ledger.frozen()
                result.frozen = frozen.get("reason") if frozen else str(exc)
                return result
            orphans = self.scan_orphans()
            for orphan_name in orphans:
                orphan_key = next(
                    (k for k, u in self.ledger.state()["units"].items()
                     if u.get("remote_name") == orphan_name
                     or any(self.remote_name(k, a) == orphan_name for a in range(1, int(u.get("attempt", 0)) + 1))),
                    f"orphan:{orphan_name}",
                )
                self.ledger.record_orphan(orphan_key, orphan_name, {"detected_utc": iso()})
            if orphans:
                self.ledger.freeze(f"orphan remote(s) present: {', '.join(orphans)}", unit=None, by="monitor")
            duplicates = self.scan_duplicates()
            for key, name, state in duplicates:
                self.ledger.record_duplicate_attempt(key, name)
                self.ledger.freeze(
                    f"duplicate attempt {name} is {state} while a later attempt is current",
                    unit=key,
                    by="monitor",
                )
            if duplicates:
                result.frozen = self.ledger.frozen().get("reason") if self.ledger.frozen() else "duplicate attempt"
            result.checked = self._reconcile(result)
            frozen = self.ledger.frozen()
            if frozen:
                result.frozen = frozen.get("reason")
            else:
                # A batch is sealed before the next one is admitted.  The final
                # short batch closes as-is; a refusal freezes the stage.
                self._close_ready_batches()
                if self.ledger.frozen():
                    result.frozen = self.ledger.frozen().get("reason")
                else:
                    self._refill(result)
            active = sum(1 for unit in self.ledger.state()["units"].values() if unit["state"] in ("reserved", "submitted", "running", "unknown"))
            result.active = active
            counts = {}
            for unit in self.ledger.state()["units"].values():
                counts[unit["state"]] = counts.get(unit["state"], 0) + 1
            result.verified = counts.get("verified", 0)
            result.completed = counts.get("verified", 0) + counts.get("stopped", 0) + counts.get("failed", 0)
            self.ledger.heartbeat(note=json.dumps(result.as_dict(), sort_keys=True))
        finally:
            if release_after:
                self.ledger.release()
        return result

    # -------------------------------------------------------------- reconcile
    def _reconcile(self, result: TickResult) -> int:
        state = self.ledger.state()
        checked = 0
        # Reconcile in manifest order, not state.json key order, so an
        # out-of-order completion cannot hide an earlier unresolved root (B1).
        order = {root.root_id: i for i, root in enumerate(self.manifest.roots)}
        units = sorted(
            state["units"].items(),
            key=lambda item: (order.get(item[1].get("root_id"), len(order)), item[1].get("attempt", 0)),
        )
        for key, unit in units:
            if unit["state"] in ("reserved", "submitted", "running", "unknown"):
                checked += 1
                self._reconcile_unit(key, unit)
            elif unit["state"] == "done" and "receipt_ok" not in unit:
                checked += 1
                self._collect_terminal(key, unit)
            elif unit["state"] == "failed" and not unit.get("scientific") and not self.ledger.frozen():
                checked += 1
                self._maybe_retry(key, unit, (unit.get("terminal_evidence") or {}).get("infrastructure_reason"))
            # A freeze stops new submissions.  It must not stop read-only
            # reconciliation of jobs that are already running (BATCH_EXECUTION
            # §4): their charges and terminal states still have to be collected.
        return checked

    def _collect_terminal(self, key: str, unit: dict) -> None:
        attempt = int(unit.get("attempt", 1))
        name = self.remote_name(key, attempt) if self._pilot() else (unit.get("remote_name") or self.remote_name(key, attempt))
        status = self.adapter.status(name, self.run_dir(name))
        if status.state in ("done", "failed"):
            self._collect(key, unit, status, name)
        else:
            self.ledger.freeze(f"terminal unit {name} has no collectable status ({status.state})", unit=key, by="monitor")

    def _reconcile_unit(self, key: str, unit: dict) -> None:
        attempt = int(unit.get("attempt", 1))
        # B4: a retried unit's earlier attempts stay visible.  If one
        # materialises after the retry, both jobs would run; freeze on it.
        for earlier in range(1, attempt):
            earlier_name = self.remote_name(key, earlier)
            earlier_status = self.adapter.status(earlier_name, self.run_dir(earlier_name))
            prior = (unit.get("attempt_terminal") or {}).get(str(earlier), {})
            prior_state = prior.get("state")
            duplicate = earlier_status.state in ("pending", "running", "unknown")
            if earlier_status.state in ("done", "failed") and prior_state not in ("done", "failed"):
                # The earlier attempt was recorded as positively absent, then
                # materialised after the retry: both runs exist.
                duplicate = True
            if duplicate:
                self.ledger.record_duplicate_attempt(key, earlier_name)
                self.ledger.freeze(
                    f"duplicate attempt {earlier_name} is {earlier_status.state} while attempt {attempt} is current",
                    unit=key,
                    by="monitor",
                )
                return
            if earlier_status.state == "unreachable":
                self.ledger.freeze(
                    f"cannot prove earlier attempt {earlier_name} absent: {earlier_status.detail or 'unreachable'}",
                    unit=key,
                    by="monitor",
                )
                return
        name = self.remote_name(key, attempt) if self._pilot() else (unit.get("remote_name") or self.remote_name(key, attempt))
        run_dir = self.run_dir(name)
        status = self.adapter.status(name, run_dir)
        if self._pilot() and unit["state"] in ("unknown", "reserved"):
            if status.state not in ("pending", "running", "done", "failed") or not status.job_id or (
                    status.unit_key != key or status.token != self._token_for(key, attempt)
                    or status.remote_name != name):
                self.ledger.freeze("pilot ambiguous job identity", unit=key, by="monitor")
                return
            self.ledger.record_submitted(key, name, status.job_id)
        if status.state in ("pending", "running"):
            # B4: the host counter must be sampled while the child is alive.
            # The terminal collect can then use the last live sample even
            # though the wrapper has already reaped the PID.
            if self.charge_probe is not None:
                try:
                    sample = self.charge_probe(unit, status)
                except Exception:  # noqa: BLE001 - a failed sample is not absence
                    sample = None
                if sample is not None:
                    self.ledger.record_charge_sample(key, sample)
            liveness = (self.manifest.stop or {}).get("liveness_timeout_seconds")
            started = status.started_utc or unit.get("started_utc")
            if liveness and started:
                try:
                    age = (self.clock() - parse_utc(started)).total_seconds()
                except (TypeError, ValueError):
                    age = None
                if age is not None and age > float(liveness):
                    self.ledger.freeze(
                        f"liveness timeout for {name}: running {age:.0f}s > {liveness}s",
                        unit=key,
                        by="monitor",
                    )
                    return
            self.ledger.record_poll(key, status.state, started_utc=status.started_utc, job_id=status.job_id)
            return
        if status.state in ("unknown", "unreachable"):
            self.ledger.record_poll(key, status.state, started_utc=status.started_utc, job_id=status.job_id)
            self.ledger.freeze(
                f"adapter reports {status.state} for {name}: {status.detail or 'no detail'}",
                unit=key,
                by="monitor",
            )
            return
        if status.state in ("done", "failed"):
            self.ledger.record_terminal(
                key,
                status.exit,
                evidence={
                    "remote_name": name,
                    "state": status.state,
                    "exit": status.exit,
                    "started_utc": status.started_utc,
                    "ended_utc": status.ended_utc,
                    "infrastructure_reason": status.infrastructure_reason,
                    # Adapter-observed terminal state, not inferred absence.
                    "adapter_verified": True,
                },
            )
            unit = self.ledger.state()["units"][key]
            self._update_infra_streak(unit, status)
            self._collect(key, unit, status, name)
            return
        # absent
        if unit["state"] in ("submitted", "running"):
            # It was acknowledged and then vanished: do not guess/resubmit.
            self.ledger.freeze(f"acknowledged unit {name} vanished from the adapter", unit=key, by="monitor")
            return
        checks = len(unit.get("absence_checks", [])) + 1
        self.ledger.record_proved_absent(key, checks)
        if checks >= STATUS_ABSENT_CHECKS:
            lost_ack = adapters.RemoteStatus(name, "failed", infrastructure_reason="infrastructure_lost_ack")
            self.ledger.record_terminal(
                key,
                None,
                evidence={
                    "remote_name": name,
                    "state": "absent",
                    "absence_checks": checks,
                    "infrastructure_reason": "infrastructure_lost_ack",
                    "adapter_verified": True,
                    "positive_absence": True,
                },
            )
            unit = self.ledger.state()["units"][key]
            self._update_infra_streak(unit, lost_ack)
            # B8: positive absence is a reconciled infrastructure stop even
            # though no driver can write a receipt.  Record the zero charge and
            # the adapter-verified Local receipt so a successful retry can
            # close with attempts [1, 2].
            self.ledger.record_charge(
                key,
                {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
                True,
                "positive absence: no process and no charge",
            )
            unit = self.ledger.state()["units"][key]
            if self.manifest.root(unit["root_id"]).local is not None:
                stop_receipt = interop.adapter_stop_receipt(
                    self.manifest,
                    unit,
                    lost_ack,
                    reason="infrastructure_lost_ack",
                    attempt=int(unit.get("attempt", 1)),
                    charges_reconciled=True,
                    actual_charge=0.0,
                    positive_absence=True,
                )
                attempt_receipt = {
                    "schema": "r1.batch.attempt-receipt/v1",
                    "unit": key,
                    "attempt": int(unit.get("attempt", 1)),
                    "remote_name": name,
                    "state": "absent",
                    "exit": None,
                    "started_utc": None,
                    "ended_utc": None,
                    "infrastructure_reason": "infrastructure_lost_ack",
                    "adapter_verified": True,
                    "positive_absence": True,
                    "verified_utc": iso(),
                    "local_receipt": stop_receipt,
                }
                if self.local_validator is not None:
                    snapshot = interop.snapshot_for_local(self.manifest, self.ledger.state())
                    ok, problem = interop.validate_local_receipt(
                        self.local_manifest, stop_receipt, snapshot, self.local_validator
                    )
                    attempt_receipt["local_validated"] = ok
                    if not ok:
                        self.ledger.freeze(
                            f"Local validator refused absent attempt {name}: {problem}",
                            unit=key,
                            by="monitor",
                        )
                        return
                self.ledger.record_attempt_receipt(key, attempt_receipt)
                unit = self.ledger.state()["units"][key]
            self._maybe_retry(key, unit, "infrastructure_lost_ack")

    def _update_infra_streak(self, unit: dict, status: adapters.RemoteStatus) -> None:
        """Derive the streak from first-attempt outcomes in manifest order (B1).

        Completion order is irrelevant: a late success from an earlier roster
        root must not erase a consecutive pair of infrastructure failures.
        """
        root_id = unit.get("root_id") or ""
        infrastructure = status.state != "done" and (
            status.infrastructure_reason is not None or status.exit is None
        )
        state = self.ledger.state()
        first = state.get("first_attempt_outcomes", {})
        roster = [root.root_id for root in self.manifest.roots]
        # The longest consecutive infra run ending at this root.
        new: list[str] = []
        if root_id in roster and first.get(root_id) == "infra":
            index = roster.index(root_id)
            cursor = index
            while cursor >= 0 and first.get(roster[cursor]) == "infra":
                new.insert(0, roster[cursor])
                cursor -= 1
        self.ledger.record_infra_streak(new, root_id, infrastructure)

    def _collect(self, key: str, unit: dict, status: adapters.RemoteStatus, name: str) -> None:
        sample = unit.get("charge_sample")
        if (
            status.charge is not None
            and unit.get("gpu_uuid")
            and status.charge.get("gpu_hours_source") == "no_sample"
        ):
            self.ledger.freeze(
                f"GPU-hour measurement for {name} produced no card sample; refusing a measured zero",
                unit=key,
                by="monitor",
            )
            return
        if (
            status.charge is not None
            and unit.get("gpu_uuid")
            and status.charge.get("gpu_hours_source") in ("env_override", "env_override_invalid")
        ):
            # C4/D3: BATCH_GPU_HOURS may be set in the unit's environment even
            # when the monitor's own environment is clean (e.g. a tmux-ssh
            # wrapper).  An override is never a measurement, so a GPU stage
            # must not verify it.
            self.ledger.freeze(
                f"GPU-hour measurement for {name} came from BATCH_GPU_HOURS, not the device; "
                "refusing an environment override",
                unit=key,
                by="monitor",
            )
            return
        sample_for_attempt = (
            sample
            if isinstance(sample, dict) and int(sample.get("attempt", 0)) == int(unit.get("attempt", 0))
            else None
        )
        reported = None
        source = "charge probe"
        lower_bound = None
        if self.charge_probe is not None:
            reported = self.charge_probe(unit, status)
            if reported is None and sample_for_attempt is not None and status.charge is not None:
                # B6: the child is gone by collect time.  The last live host
                # sample is a lower bound, not an equality claim: the wrapper's
                # final charge may include work after the last poll.
                lower_bound = sample_for_attempt
        else:
            probe = getattr(self.adapter, "scheduler_charge", None)
            reported = probe(name, self.run_dir(name)) if probe is not None else None
            source = "adapter scheduler report"
        max_age = (self.manifest.accounting or {}).get("max_charge_age_seconds")
        tolerance = float((self.manifest.accounting or {}).get("charge_tolerance", 1e-6))
        independent = False
        if self._pilot() and (reported is None or status.charge is None or lower_bound is not None):
            self.ledger.freeze("pilot requires independent terminal billing", unit=key, by="monitor")
            return
        if lower_bound is not None:
            independent = True
            observed = lower_bound.get("observed_utc")
            ended = status.ended_utc
            try:
                gap = (parse_utc(ended) - parse_utc(observed)).total_seconds()
            except (TypeError, ValueError):
                self.ledger.freeze(
                    f"host charge sample for {name} has no usable observation time",
                    unit=key,
                    by="monitor",
                )
                return
            if gap < -tolerance:
                self.ledger.freeze(
                    f"host charge sample for {name} is after the terminal time by {-gap:.0f}s",
                    unit=key,
                    by="monitor",
                )
                return
            if max_age and gap > float(max_age):
                self.ledger.freeze(
                    f"host charge sample for {name} is stale: last sample {gap:.0f}s before exit > {max_age}s",
                    unit=key,
                    by="monitor",
                )
                return
            verdict = receipts.reconcile_charge_lower_bound(status.charge, lower_bound, tolerance=tolerance)
            detail = (
                f"last live host sample {lower_bound.get('cpu_hours')} cpu-h / "
                f"{lower_bound.get('gpu_hours')} gpu-h, {gap:.1f}s before exit; "
                "terminal charge at or above it (lower-bound reconciliation)"
            )
            self.ledger.record_charge(key, status.charge, verdict.ok, detail)
            if not verdict.ok:
                self.ledger.freeze(f"charge mismatch on {name}: {'; '.join(verdict.problems)}", unit=key, by="monitor")
                return
        elif reported is not None:
            independent = True
            if max_age:
                observed = (reported or {}).get("observed_utc")
                try:
                    age = (self.clock() - parse_utc(observed)).total_seconds()
                except (TypeError, ValueError):
                    self.ledger.freeze(
                        f"accounting for {name} has no usable observation time; freshness required",
                        unit=key,
                        by="monitor",
                    )
                    return
                if age > float(max_age):
                    self.ledger.freeze(
                        f"accounting for {name} is stale: observed {age:.0f}s ago > {max_age}s",
                        unit=key,
                        by="monitor",
                    )
                    return
            # N11: the signature is reconcile_charge(actual, reported).
            verdict = receipts.reconcile_charge(
                status.charge,
                reported,
                tolerance=tolerance,
            )
            if self._pilot():
                if not verdict.ok:
                    self.ledger.freeze("pilot billing mismatch", unit=key, by="monitor")
                    return
                ok, seal = self._pilot_check(terminal=(key, unit["attempt"]), observed=status)
                if not ok:
                    return
                self.ledger.append("charge", unit=key, charge=reported, ok=True,
                                   attempt=unit["attempt"], pilot_seal=seal)
            else:
                self.ledger.record_charge(key, reported, verdict.ok, "; ".join(verdict.problems) or None)
            if not verdict.ok:
                self.ledger.freeze(f"charge mismatch on {name}: {'; '.join(verdict.problems)}", unit=key, by="monitor")
                return
        elif status.charge is not None:
            # No independent scheduler report: accrue the unit estimate but
            # record it as unverified, never as a reconciled charge.
            self.ledger.record_charge(
                key,
                status.charge,
                None,
                f"no independent {source}; unit estimate is unverified",
            )
        if status.state != "done":
            unit = self.ledger.state()["units"][key]
            reason = status.infrastructure_reason or ("infrastructure_node" if status.exit is None else None)
            attempt_receipt = {
                "schema": "r1.batch.attempt-receipt/v1",
                "unit": key,
                "attempt": unit.get("attempt"),
                "remote_name": name,
                "state": status.state,
                "exit": status.exit,
                "started_utc": status.started_utc,
                "ended_utc": status.ended_utc,
                "infrastructure_reason": status.infrastructure_reason,
                "adapter_verified": True,
                "verified_utc": iso(),
            }
            root = self.manifest.root(unit["root_id"])
            if root.local is not None:
                # A failed attempt still carries Local's receipt fields: either
                # a scientific_failure (retained, not retried) or an
                # infrastructure_stop (retry-pending).  The driver writes the
                # sidecar for both; Local's validator checks it here.
                process_receipt = {
                    "remote_name": name,
                    "charge_verified": independent,
                    "verified_utc": iso(),
                }
                try:
                    local_receipt = interop.local_receipt_for_unit(self.manifest, unit, status, process_receipt)
                except interop.InteropContradiction as exc:
                    self.ledger.freeze(
                        f"Local driver status contradicts adapter truth for {name}: {exc}", unit=key, by="monitor"
                    )
                    return
                except interop.InteropReceiptAbsent as exc:
                    if reason is None:
                        self.ledger.freeze(
                            f"Local attempt receipt projection failed for {name}: {exc}", unit=key, by="monitor"
                        )
                        return
                    # B7: a node/card/disk/scheduler/ssh failure normally kills
                    # the driver before it can write the sidecar.  Only a
                    # genuinely absent sidecar may be synthesized from the
                    # adapter's terminal infrastructure evidence; no scientific
                    # field is invented.
                    charge_reconciled = unit.get("charge_ok") is True or (
                        not self.manifest.accounting.get("require_independent_charge", True)
                        and status.charge is not None
                    )
                    local_receipt = interop.adapter_stop_receipt(
                        self.manifest,
                        unit,
                        status,
                        reason=reason,
                        attempt=int(unit.get("attempt", 1)),
                        charges_reconciled=charge_reconciled,
                        actual_charge=float((status.charge or {}).get("money_cny", 0.0)),
                    )
                    if not charge_reconciled:
                        # An unresolved charge position is a halt, not an
                        # automatic retry (BATCH_EXECUTION §4).
                        self.ledger.freeze(
                            f"infrastructure stop {name} has unresolved charges; retry needs disposition",
                            unit=key,
                            by="monitor",
                        )
                        return
                except interop.InteropError as exc:
                    # N14: the driver sidecar is present (a corrupt or
                    # contradictory JSON document) but cannot be projected.
                    # Synthesizing "no child started" here would under-count a
                    # partly run attempt, so preserve the evidence and freeze.
                    self.ledger.freeze(
                        f"Local driver sidecar for {name} is present but cannot be projected: {exc}",
                        unit=key,
                        by="monitor",
                    )
                    return
                attempt_receipt["local_receipt"] = local_receipt
                if self.local_validator is not None:
                    snapshot = interop.snapshot_for_local(self.manifest, self.ledger.state())
                    ok, problem = interop.validate_local_receipt(
                        self.local_manifest, local_receipt, snapshot, self.local_validator
                    )
                    attempt_receipt["local_validated"] = ok
                    if not ok:
                        self.ledger.freeze(
                            f"Local validator refused failed attempt {name}: {problem}",
                            unit=key,
                            by="monitor",
                        )
                        return
            self.ledger.record_attempt_receipt(key, attempt_receipt)
            if root.local is not None and local_receipt["status"] == "policy_stop":
                self.ledger.freeze(f"Local policy stop for {name}", unit=key, by="monitor")
                return
            if reason is None:
                # M3: a scientific failure is a retained terminal result, not a
                # retry and not a whole-stage freeze.
                self.ledger.record_scientific(key, attempt_receipt)
                return
            self._maybe_retry(key, unit, reason)
            return
        verdict = receipts.verify_unit_terminal(
            state=status.state,
            exit_code=status.exit,
            token=status.token,
            expected_token=self._token_for(key, int(unit.get("attempt", 1))),
            unit_key=status.unit_key,
            expected_unit_key=key,
            artifacts=status.artifacts,
            required_artifacts=self.required_artifacts,
            pins=status.pins,
            expected_pins=self.expected_pins,
        )
        receipt = {
            "schema": "r1.batch.receipt/v1",
            "unit": key,
            "attempt": unit.get("attempt"),
            "remote_name": name,
            "exit": status.exit,
            "started_utc": status.started_utc,
            "ended_utc": status.ended_utc,
            "charge": status.charge,
            "artifacts": status.artifacts or {},
            "pins": status.pins or {},
            "charge_verified": independent,
            "verified_utc": iso(),
        }
        # The integration receipt: one Compute unit is one Local root, so the
        # Local scientific receipt is projected from the driver sidecar and the
        # process facts, then checked by Local's independent validator.
        root = self.manifest.root(unit["root_id"])
        if root.local is not None:
            try:
                local_receipt = interop.local_receipt_for_unit(self.manifest, unit, status, receipt)
            except interop.InteropError as exc:
                self.ledger.freeze(
                    f"Local receipt projection failed for {name}: {exc}", unit=key, by="monitor"
                )
                return
            receipt["local_receipt"] = local_receipt
            if self.local_validator is not None:
                snapshot = interop.snapshot_for_local(self.manifest, self.ledger.state())
                ok, problem = interop.validate_local_receipt(
                    self.local_manifest, local_receipt, snapshot, self.local_validator
                )
                receipt["local_validated"] = ok
                if not ok:
                    self.ledger.freeze(
                        f"Local validator refused {name}: {problem}", unit=key, by="monitor"
                    )
                    return
        self.ledger.record_receipt(key, verdict.ok, list(verdict.problems), receipt)
        if not verdict.ok:
            self.ledger.freeze(f"receipt verification failed for {name}: {'; '.join(verdict.problems)}", unit=key, by="monitor")
            return
        if self.manifest.accounting.get("require_independent_charge") and not independent:
            self.ledger.freeze(
                f"no independent charge report for {name}; accounting required by the stage manifest",
                unit=key,
                by="monitor",
            )

    def _maybe_retry(self, key: str, unit: dict, reason: str | None) -> None:
        evidence = unit.get("terminal_evidence") or {}
        if evidence.get("adapter_verified") is not True:
            self.ledger.freeze(
                f"retry refused for {key}: the old attempt has no adapter-verified terminal state",
                unit=key,
                by="monitor",
            )
            return
        # B2: an explicit stage waiver is the manifest's
        # ``require_independent_charge: false``.  Otherwise work and charges
        # must reconcile before a retry.
        if self.manifest.accounting.get("require_independent_charge") and unit.get("charge_ok") is not True:
            self.ledger.freeze(
                f"retry refused for {key}: charges are not reconciled (charge_ok={unit.get('charge_ok')!r})",
                unit=key,
                by="monitor",
            )
            return
        root_id = unit.get("root_id") or ""
        if self.local_manifest is not None and self.manifest.root(root_id).local is not None:
            from .policy import BatchStop, RetryDecision, retry_decision
            snapshot = interop.snapshot_for_local(self.manifest, self.ledger.state())
            try:
                decision = retry_decision(self.local_manifest, snapshot, root_id)
            except BatchStop as exc:
                self.ledger.freeze(f"Local retry policy refused {key}: {exc}", unit=key, by="monitor")
                return
            if decision is RetryDecision.HOLD:
                return
            if decision is RetryDecision.DENY:
                first = self.ledger.state().get("first_attempt_outcomes", {})
                roster = [root.root_id for root in self.manifest.roots]
                adjacent = any(first.get(left) == first.get(right) == "infra"
                               for left, right in zip(roster, roster[1:]))
                detail = ("two consecutive distinct roots have an infrastructure first-attempt failure"
                          if adjacent else "Local retry policy denied the attempt")
                self.ledger.freeze(f"retry refused for {key}: {detail}", unit=key, by="monitor")
                return
            self.ledger.record_retry(key, reason or "unknown", {"decision": "allow"})
            return
        # B1: a retry may not run ahead of an earlier roster root that has no
        # first-attempt outcome yet (out-of-order gap).
        roster = [root.root_id for root in self.manifest.roots]
        first = self.ledger.state().get("first_attempt_outcomes", {})
        if root_id in roster:
            earlier = roster[: roster.index(root_id)]
            missing = [rid for rid in earlier if rid not in first]
            if missing:
                # B1 reference behaviour: hold the retry, do not halt the
                # stage.  The unit stays failed and is reconsidered on a later
                # tick once every earlier roster root has a first outcome.
                return
        # B1: two consecutive distinct roots with a first-attempt
        # infrastructure failure stop the line, independent of completion order.
        streak = self._infra_streak()
        adjacent_infra = False
        for left, right in zip(roster, roster[1:]):
            if first.get(left) == first.get(right) == "infra":
                adjacent_infra = True
                break
        if adjacent_infra:
            self.ledger.freeze(
                f"retry refused for {key}: two consecutive distinct roots have an infrastructure "
                f"first-attempt failure (first-attempt outcomes {first})",
                unit=key,
                by="monitor",
            )
            return
        failures = sum(1 for a in unit.get("attempts", []) if a.get("result") == "failed")
        verdict = receipts.assess_retry(
            reason=reason,
            allowlist=self.manifest.retry.get("allowlist", []),
            per_unit_failures=failures,
            max_per_unit=int(self.manifest.retry.get("max_per_unit", 1)),
            consecutive_infra_roots=streak,
            root_id=unit.get("root_id", ""),
            streak_limit=int(self.manifest.retry.get("streak_limit", 2)),
        )
        if verdict.ok:
            self.ledger.record_retry(key, reason or "unknown", {"streak": streak})
        else:
            self.ledger.freeze(f"retry refused for {key}: {'; '.join(verdict.problems)}", unit=key, by="monitor")

    def _infra_streak(self) -> list[str]:
        # Durable across retries and successes: a successful retry does not
        # erase the host-level streak.  The ledger records the root of every
        # attempt that ended with an infrastructure reason.
        return list(self.ledger.state().get("infra_roots", []))

    # ----------------------------------------------------------------- refill
    def _open_batch_number(self) -> int:
        batches = interop.batches(self.manifest)
        closed = self.ledger.state().get("batch_closes") or {}
        for number in range(1, len(batches) + 1):
            if str(number) not in closed:
                return number
        return len(batches) + 1

    def _close_ready_batches(self) -> None:
        """Seal every complete batch in order before admitting the next one."""
        for number, root_ids in enumerate(interop.batches(self.manifest), start=1):
            if str(number) in (self.ledger.state().get("batch_closes") or {}):
                continue
            units = {}
            for key, unit in self.ledger.state()["units"].items():
                if unit.get("root_id") in root_ids:
                    current = units.get(unit["root_id"])
                    if current is None or int(unit.get("attempt", 0)) > int(current.get("attempt", 0)):
                        units[unit["root_id"]] = unit
            if any(root_id not in units for root_id in root_ids):
                return
            if any(
                unit.get("state") not in ("verified", "failed", "stopped")
                or (unit.get("state") == "failed" and not unit.get("scientific"))
                for unit in units.values()
            ):
                return
            try:
                if self._pilot() and not self._pilot_check(closing=number)[0]:
                    return
                interop.close_batch(
                    self.manifest,
                    self.ledger,
                    number,
                    local_validator=self.local_validator,
                    local_manifest=self.local_manifest,
                )
            except (interop.InteropError, LedgerError, BatchStop) as exc:
                self.ledger.freeze(f"batch {number} close refused: {exc}", by="monitor")
                return

    def _refill(self, result: TickResult) -> None:
        state = self.ledger.state()
        active = sum(1 for unit in state["units"].values() if unit["state"] in ("reserved", "submitted", "running", "unknown"))
        free = max(0, self.manifest.concurrency - active)
        if free == 0:
            # No refusal is observed this tick, so no transient streak is
            # consecutive with the next one.
            stale = list((state.get("transient_blocks") or {}).keys())
            if stale:
                self.ledger.clear_transient_blocks(stale)
            return
        blocked_this_tick: set[str] = set()
        open_batch = self._open_batch_number()
        for root in self.manifest.roots:
            if free <= 0:
                break
            key = self.key_for(root)
            unit = state["units"].get(key)
            # A retry of an already-closed batch's root is still that batch's
            # attempt (Local reserves it after the close); only a *new* root
            # may not cross an unclosed boundary.
            retrying = unit is not None and (
                unit.get("state") == "retry_pending" or int(unit.get("attempt", 0)) >= 1
            )
            if interop.batch_number(self.manifest, root.root_id) != open_batch and not retrying:
                # BATCH_EXECUTION §1: never fill through an unclosed batch
                # boundary; the next batch starts only after the close.
                continue
            if unit is not None and unit["state"] == "failed" and not unit.get("scientific") and self._retry_blocked_by_gap(root.root_id):
                # The reference protocol holds later submissions behind an
                # earlier roster root with no first-attempt outcome.
                break
            if unit is not None and unit["state"] in ("verified", "done", "failed", "stopped", "submitted", "running", "unknown", "reserved"):
                continue
            if unit is not None and unit["state"] == "retry_pending":
                if not self._retry_admissible(key, unit):
                    continue
            verdict = self._admit(root, state, key)
            if not verdict.ok:
                if any("Local accounting admission refused" in problem for problem in verdict.problems):
                    reason = f"Local accounting admission STOP for {key}: {'; '.join(verdict.problems)}"
                    self.ledger.freeze(reason, unit=key, by="monitor")
                    result.frozen = reason
                    return
                if verdict.sibling:
                    # C3: the card is held by this stage's own in-flight unit.
                    # Report the wait, but do not feed the bounded stuck-lane
                    # counter: the sibling is responsible for its own progress.
                    detail = {
                        "root_id": root.root_id,
                        "problems": list(verdict.problems),
                        "transient": False,
                        "sibling": True,
                        "consecutive_ticks": 0,
                        "reservation": self._reservation_for(root),
                    }
                    self.ledger.record_blocked("blocked_cap", key, detail)
                    result.blocked += 1
                    continue
                if verdict.transient:
                    # Only a refusal that can clear on its own stays a block,
                    # and only for a bounded number of consecutive refills.
                    streak = int((state.get("transient_blocks") or {}).get(root.root_id, 0)) + 1
                    blocked_this_tick.add(root.root_id)
                    kind = "blocked_disk" if any("disk" in problem for problem in verdict.problems) else "blocked_cap"
                    detail = {
                        "root_id": root.root_id,
                        "problems": list(verdict.problems),
                        "transient": True,
                        "consecutive_ticks": streak,
                        "limit": TRANSIENT_BLOCK_TICKS,
                        "reservation": self._reservation_for(root),
                    }
                    if streak >= TRANSIENT_BLOCK_TICKS:
                        reason = (
                            f"transient admission refusal for {key} persisted {streak} consecutive ticks: "
                            f"{'; '.join(verdict.problems)}"
                        )
                        self.ledger.freeze(reason, unit=key, by="monitor", detail=detail)
                        result.frozen = reason
                        return
                    self.ledger.record_blocked(kind, key, detail)
                    result.blocked += 1
                    continue
                # A hard-cap breach or a non-transient disk shortfall cannot
                # clear on its own (BATCH_EXECUTION §4).  Freeze with the unit,
                # the concrete reason and the reservation instead of appending
                # blocked_cap/blocked_disk on every tick (I1).
                reason = f"admission refused for {key}: {'; '.join(verdict.problems)}"
                detail = {
                    "root_id": root.root_id,
                    "problems": list(verdict.problems),
                    "transient": False,
                    "reservation": self._reservation_for(root),
                }
                self.ledger.freeze(reason, unit=key, by="monitor", detail=detail)
                result.frozen = reason
                return
            attempt = int(unit.get("attempt", 0)) + 1 if unit else 1
            name = self.remote_name(key, attempt)
            fields = {}
            if self._pilot():
                ok, binding = self._pilot_check(candidate=root)
                if not ok:
                    result.frozen = self.ledger.frozen()["reason"]
                    return
                fields["pilot_assignment"], fields["pilot_ms"] = binding
            self.ledger.begin_attempt(
                key,
                root.root_id,
                list(root.command),
                spec={"arm": root.arm, "repeat": root.repeat, "seed": root.seed},
                gpu_hours=root.gpu_hours,
                cpu_hours=root.cpu_hours,
                money_cny=root.money_cny,
                reserved_bytes=root.reserved_bytes,
                peak_bytes=root.peak_bytes,
                gpu_uuid=root.gpu_uuid,
                **fields,
            )
            token = self._token_for(key, attempt)
            run_dir = self.run_dir(name)
            allowed_roots = [str(self.manifest.host["run_root"])]
            if self.manifest.host.get("code_root"):
                allowed_roots.append(str(self.manifest.host["code_root"]))
            # B4: refresh the heartbeat and re-assert the fence immediately
            # before the submit side effect, then pass the epoch so the
            # adapter/wrapper can refuse a takeover that lands mid-submit.
            self.ledger.heartbeat(note=f"pre-submit {name}")
            self.ledger.assert_writer()
            try:
                submission = self.adapter.submit(
                    name,
                    key,
                    list(root.command),
                    run_dir,
                    token,
                    allowed_roots=tuple(allowed_roots),
                    script_index=root.script_index,
                    script_sha256=root.script_sha256,
                    executable_sha256=root.executable_sha256,
                    writer_epoch=self.ledger.epoch,
                    ledger_lock=str(self.ledger.lock_path),
                    gpu_uuid=root.gpu_uuid,
                    fence_check=self.ledger.assert_writer,
                )
            except Fenced:
                # This writer lost the ledger; the adapter refused the side
                # effect (or must be reconciled by the new writer).  Do not
                # record anything through the stale fence.
                raise
            except adapters.LostAck:
                self.ledger.record_unknown(key, f"submit acknowledgement lost for {name}")
                result.submitted += 1
                free -= 1
                if self._pilot():
                    return
                continue
            except Exception as exc:  # noqa: BLE001
                # The adapter may have created the job before raising.  A
                # generic exception is therefore an ambiguous state, not a
                # terminal failure: never retry it.  Reconcile by stable name.
                self.ledger.record_unknown(key, f"submit raised after launch may have happened: {exc!r}")
                result.submitted += 1
                free -= 1
                if self._pilot():
                    return
                continue
            self.ledger.record_submitted(key, submission.remote_name, submission.job_id)
            # B6: take one host sample immediately after submit as well.  A
            # short unit can finish before the first polling tick and then no
            # later observation exists; this first sample is still a valid
            # lower bound.  The ledger stamps it with the attempt.
            if self.charge_probe is not None:
                try:
                    live_status = self.adapter.status(name, run_dir)
                except Exception:  # noqa: BLE001 - a failed sample is not absence
                    live_status = None
                if live_status is not None and live_status.state in ("pending", "running"):
                    try:
                        sample = self.charge_probe(self.ledger.state()["units"][key], live_status)
                    except Exception:  # noqa: BLE001
                        sample = None
                    if sample is not None:
                        self.ledger.record_charge_sample(key, sample)
            if root.gpu_uuid and (self.occupancy_probe is not None or self.gpu_probe is not None):
                probe = self.occupancy_probe or self.gpu_probe
                try:
                    if not probe(root.gpu_uuid):
                        self.ledger.freeze(
                            f"GPU {root.gpu_uuid} not visible after spawning {name}",
                            unit=key,
                            by="monitor",
                        )
                except Exception as exc:  # noqa: BLE001
                    self.ledger.freeze(
                        f"post-spawn GPU probe failed for {name}: {exc!r}",
                        unit=key,
                        by="monitor",
                    )
            result.submitted += 1
            free -= 1
        # A root that is no longer refused this tick ends its transient streak.
        stale = [
            root_id
            for root_id in (self.ledger.state().get("transient_blocks") or {})
            if root_id not in blocked_this_tick
        ]
        if stale:
            self.ledger.clear_transient_blocks(stale)

    @staticmethod
    def _reservation_for(root: manifest_mod.Root) -> dict:
        return {
            "root_id": root.root_id,
            "gpu_hours": root.gpu_hours,
            "cpu_hours": root.cpu_hours,
            "money_cny": root.money_cny,
            "reserved_bytes": root.reserved_bytes,
            "peak_bytes": root.peak_bytes,
            "gpu_uuid": root.gpu_uuid,
        }

    def _retry_blocked_by_gap(self, root_id: str) -> bool:
        roster = [root.root_id for root in self.manifest.roots]
        if root_id not in roster:
            return False
        first = self.ledger.state().get("first_attempt_outcomes", {})
        return any(rid not in first for rid in roster[: roster.index(root_id)])

    def _retry_admissible(self, key: str, unit: dict) -> bool:
        failures = [a for a in unit.get("attempts", []) if a.get("result") == "failed"]
        return len(failures) <= int(self.manifest.retry.get("max_per_unit", 1))

    def _token_for(self, key: str, attempt: int) -> str:
        # Stable across monitor restarts: owner identity must not change it.
        return f"{self.manifest.stage_digest[:8]}:{key[:12]}:a{attempt}"

    def _admit(self, root: manifest_mod.Root, state: dict, key: str) -> receipts.Verdict:
        if root.local is not None and self.local_manifest is not None:
            budgets = root.local["budgets"]
            audit = root.local["audit_policy"]
            proposed = {
                "reservation": {
                    "worker_runs": budgets["worker_runs"],
                    "manager_calls": budgets["manager_calls"],
                    "device_seconds": budgets["device_seconds"],
                    "cpu_seconds": budgets["cpu_seconds"],
                    "tokens": budgets["tokens"],
                    "reserved_charge": budgets["reserved_charge"],
                    "fresh_audit_seeds": audit["fresh_seeds"],
                }
            }
            snapshot = interop.snapshot_for_local(self.manifest, state)
            try:
                check_accounting(self.local_manifest, snapshot, proposed)
            except BatchStop as exc:
                return receipts.Verdict(False, (f"Local accounting admission refused: {exc}",))
        used = state["charges"]
        unverified = state.get("unverified_charges", {})
        pending_gpu = pending_cpu = pending_money = 0.0
        pending_bytes = 0
        for other_key, unit in state["units"].items():
            if other_key == key or unit["state"] not in ("reserved", "submitted", "running", "unknown", "retry_pending"):
                continue
            reserved = unit.get("reserved_charge") or {}
            pending_gpu += float(reserved.get("gpu_hours", 0.0))
            pending_cpu += float(reserved.get("cpu_hours", 0.0))
            pending_money += float(reserved.get("money_cny", 0.0))
            pending_bytes += int(reserved.get("reserved_bytes", 0)) + int(reserved.get("peak_bytes", 0))
        cap = self.manifest.caps
        verdict = receipts.cap_admission(
            counters_units=sum(
                1
                for other_key, unit in state["units"].items()
                if other_key != key and unit["state"] in ("reserved", "submitted", "running", "unknown", "done", "verified")
            ),
            max_units=int(cap["max_units"]),
            unit_gpu_hours=root.gpu_hours,
            used_gpu_hours=float(used.get("gpu_hours", 0.0)) + float(unverified.get("gpu_hours", 0.0)) + pending_gpu,
            cap_gpu_hours=float(cap["gpu_hours"]),
            unit_cpu_hours=root.cpu_hours,
            used_cpu_hours=float(used.get("cpu_hours", 0.0)) + float(unverified.get("cpu_hours", 0.0)) + pending_cpu,
            cap_cpu_hours=float(cap["cpu_hours"]),
            unit_money=root.money_cny,
            used_money=float(used.get("money_cny", 0.0)) + float(unverified.get("money_cny", 0.0)) + pending_money,
            cap_money=float(cap["money_cny"]),
        )
        if not verdict.ok:
            return verdict
        # m4: the remaining hard caps are counted in their own units over the
        # same durable ledger, including in-flight reservations.
        extra = self._extra_cap_problems(root, state, key)
        if extra:
            return receipts.Verdict(False, tuple(extra))
        try:
            free = self.adapter.disk_free(self.run_root)
        except Exception as exc:  # noqa: BLE001
            return receipts.Verdict(False, (f"disk probe failed: {exc!r}",), transient=True)
        verdict = receipts.disk_admission(free, root.reserved_bytes, root.peak_bytes, pending_bytes=pending_bytes)
        if not verdict.ok:
            return verdict
        if root.gpu_uuid:
            # One lane per card per tick.  Evaluate the hard cap and disk
            # admission first so their exact refusal is the freeze reason,
            # never a generic busy-lane block that masks a breached cap.
            for other_key, other in state["units"].items():
                if other_key == key or other["state"] not in ("reserved", "submitted", "running", "unknown", "retry_pending"):
                    continue
                if other.get("gpu_uuid") == root.gpu_uuid:
                    return receipts.Verdict(
                        False,
                        (f"GPU {root.gpu_uuid} already reserved by in-flight unit {other_key}",),
                        transient=True,
                        sibling=True,
                    )
            probe = self.gpu_probe
            if probe is None:
                from .gpu import default_probe

                probe = default_probe
            try:
                if not probe(root.gpu_uuid):
                    return receipts.Verdict(
                        False, (f"GPU {root.gpu_uuid} not visible/free",), transient=True
                    )
            except Exception as exc:  # noqa: BLE001
                return receipts.Verdict(False, (f"GPU probe failed: {exc!r}",), transient=True)
        return verdict

    def _extra_cap_problems(self, root: manifest_mod.Root, state: dict, key: str) -> list[str]:
        """Per-arm, per-worker, token, device-hour and USD hard caps (m4)."""
        problems: list[str] = []
        caps = self.manifest.caps
        per_arm = caps.get("per_arm") or {}
        per_worker = caps.get("per_worker") or {}
        counts_arm: dict[str, int] = {}
        counts_worker: dict[str, int] = {}
        tokens = 0.0
        device_hours = 0.0
        money_usd = 0.0
        for other_key, unit in state["units"].items():
            if other_key == key:
                continue
            try:
                other = self.manifest.root(unit["root_id"])
            except KeyError:
                continue
            if unit.get("state") == "pending" and not unit.get("attempt"):
                continue
            for arm in other.arms or (other.arm,):
                counts_arm[arm] = counts_arm.get(arm, 0) + 1
            if other.worker:
                counts_worker[other.worker] = counts_worker.get(other.worker, 0) + 1
            tokens += float(other.tokens)
            device_hours += float(other.device_hours if other.device_hours is not None else other.gpu_hours + other.cpu_hours)
            money_usd += float(other.money_usd)
        for arm in root.arms or (root.arm,):
            if arm in per_arm and counts_arm.get(arm, 0) + 1 > int(per_arm[arm]):
                problems.append(f"per-arm cap reached for {arm!r} ({counts_arm.get(arm, 0)}+1 > {per_arm[arm]})")
        if root.worker and root.worker in per_worker and counts_worker.get(root.worker, 0) + 1 > int(per_worker[root.worker]):
            problems.append(
                f"per-worker cap reached for {root.worker!r} ({counts_worker.get(root.worker, 0)}+1 > {per_worker[root.worker]})"
            )
        if "max_tokens" in caps and tokens + float(root.tokens) > float(caps["max_tokens"]):
            problems.append(f"token cap: {tokens}+{root.tokens} > {caps['max_tokens']}")
        this_device = float(root.device_hours if root.device_hours is not None else root.gpu_hours + root.cpu_hours)
        if "max_device_hours" in caps and device_hours + this_device > float(caps["max_device_hours"]):
            problems.append(f"device-hour cap: {device_hours}+{this_device} > {caps['max_device_hours']}")
        if "max_money_usd" in caps and money_usd + float(root.money_usd) > float(caps["max_money_usd"]):
            problems.append(f"USD cap: {money_usd}+{root.money_usd} > {caps['max_money_usd']}")
        return problems

    def scan_orphans(self) -> list[str]:
        known = set()
        for unit in self.ledger.state()["units"].values():
            if unit.get("remote_name"):
                known.add(unit["remote_name"])
            # A lost acknowledgement happens after the adapter created the run
            # directory but before ``submitted`` was recorded.  Names up to the
            # unit's current attempt belong to this unit; a directory for an
            # attempt the ledger has not reached is a genuine orphan.
            unit_key_value = unit.get("key")
            if unit_key_value:
                for attempt in range(1, int(unit.get("attempt", 0)) + 1):
                    known.add(self.remote_name(unit_key_value, attempt))
        found = []
        prefix = f"b{self.manifest.stage_digest[:8]}-"
        if not self.run_root.exists():
            return found
        for child in sorted(self.run_root.iterdir()):
            if not child.is_dir() or not child.name.startswith(prefix):
                continue
            if child.name in known:
                continue
            status = self.adapter.status(child.name, child)
            # An unaccounted completed or failed job is as much an orphan as a
            # running one: it may have spent a charge that the ledger never saw.
            if status.state in ("pending", "running", "done", "failed"):
                found.append(child.name)
        return found

    def scan_duplicates(self) -> list[tuple[str, str, str]]:
        """Return earlier attempts that are not positively absent (B4).

        A retry is only safe after the old attempt is verifiably terminal.  An
        earlier attempt that is still pending/running, ambiguous, or that
        materialises after it was recorded absent is a duplicate.
        """
        found: list[tuple[str, str, str]] = []
        for key, unit in self.ledger.state()["units"].items():
            attempt = int(unit.get("attempt", 0))
            for earlier in range(1, attempt):
                name = self.remote_name(key, earlier)
                status = self.adapter.status(name, self.run_dir(name))
                prior = (unit.get("attempt_terminal") or {}).get(str(earlier), {})
                prior_state = prior.get("state")
                if status.state in ("pending", "running", "unknown", "unreachable"):
                    found.append((key, name, status.state))
                elif status.state in ("done", "failed") and prior_state not in ("done", "failed"):
                    found.append((key, name, status.state))
        return found

    def loop(self, *, interval: float = 60.0, max_ticks: int | None = None, release_after: bool = True) -> list[dict]:
        ticks: list[dict] = []
        self.ledger.acquire(self.owner, self.host)
        try:
            n = 0
            while True:
                result = self.run_once(release_after=False)
                ticks.append(result.as_dict())
                n += 1
                if max_ticks is not None and n >= max_ticks:
                    break
                if all(unit["state"] in ("verified", "stopped", "failed") for unit in self.ledger.state()["units"].values()) and len(self.ledger.state()["units"]) >= len(self.manifest.roots):
                    break
                time.sleep(interval)
        finally:
            if release_after:
                self.ledger.release()
        return ticks


def _status_dump(ledger: Ledger) -> dict:
    return {"summary": ledger.summary(), "state": ledger.state()}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="r1.batch.monitor")
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--ledger", required=True)
    parser.add_argument("--owner", default="batch-monitor")
    parser.add_argument("--host", default=None)
    parser.add_argument("--once", action="store_true")
    parser.add_argument("--loop", action="store_true")
    parser.add_argument("--interval", type=float, default=60.0)
    parser.add_argument("--max-ticks", type=int, default=None)
    parser.add_argument("--stale-after", type=float, default=120.0)
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--clear-freeze", default=None)
    parser.add_argument("--local-manifest", default=None)
    args = parser.parse_args(argv)
    manifest = manifest_mod.load(args.manifest)
    ledger = Ledger(args.ledger, stale_after_s=args.stale_after)
    if args.status:
        print(json.dumps(_status_dump(ledger), indent=2, sort_keys=True))
        return 0
    if manifest.authorization.get("authorization_row") == "R1-B-BUDGET-PILOT-P":
        parser.error("pilot CLI disabled pending reviewed launch bindings")
    if args.clear_freeze:
        by, _, reason = args.clear_freeze.partition(":")
        if not by or not reason:
            parser.error("--clear-freeze needs BY:REASON")
        ledger.acquire(args.owner, args.host)
        try:
            ledger.clear_freeze(by, reason)
        finally:
            ledger.release()
        return 0
    if args.once and args.loop:
        parser.error("choose --once or --loop")
    adapter = _make_adapter(manifest)
    gpu_probe, occupancy_probe, charge_probe = _make_probes(manifest)
    local_manifest = None
    local_validator = None
    if any(root.local is not None for root in manifest.roots):
        if not args.local_manifest:
            parser.error("a Local-carried manifest requires --local-manifest and Local's validator")
        from r1.batch import policy as local_policy

        local_manifest = local_policy.parse_manifest(json.loads(Path(args.local_manifest).read_text()))
        local_validator = local_policy.validate_receipt
    monitor = Monitor(
        manifest,
        adapter,
        ledger,
        owner=args.owner,
        host=args.host,
        gpu_probe=gpu_probe,
        occupancy_probe=occupancy_probe,
        charge_probe=charge_probe,
        local_manifest=local_manifest,
        local_validator=local_validator,
    )
    if args.loop or not args.once:
        ticks = monitor.loop(interval=args.interval, max_ticks=args.max_ticks)
        print(json.dumps({"ticks": ticks, "summary": ledger.summary()}, indent=2, sort_keys=True))
    else:
        result = monitor.run_once(release_after=True)
        print(json.dumps({"tick": result.as_dict(), "summary": ledger.summary()}, indent=2, sort_keys=True))
    return 0 if not ledger.frozen() else 2


def _ssh_runner(alias: str):
    import subprocess

    ssh_opts = ["-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=5"]

    def runner(argv: list[str]):
        base = ["ssh", *ssh_opts, alias]
        try:
            if argv and argv[0] == "cat":
                return subprocess.run([*base, "cat", argv[1]], text=True, capture_output=True, timeout=30)
            if argv and argv[0] == "df":
                return subprocess.run([*base, "df", *argv[1:]], text=True, capture_output=True, timeout=30)
            return subprocess.run([*base, *argv], text=True, capture_output=True, timeout=30)
        except subprocess.TimeoutExpired as exc:
            # A hung ssh is not absence; the adapter maps 124 to
            # ``unreachable`` and the monitor freezes.
            return subprocess.CompletedProcess(argv, 124, "", f"ssh timeout: {exc}")

    return runner


def _make_probes(manifest: manifest_mod.StageManifest):
    """Host-side independent probes for the CLI.

    Synthetic tests inject their own; a real backend must not fall back to the
    monitor's own host for a remote card.
    """
    from . import charge as charge_mod
    from . import gpu as gpu_mod

    kind = manifest.host.get("kind")
    if kind == "synthetic":
        return None, None, None
    if kind == "local":
        import subprocess

        runner = lambda argv: subprocess.run(argv, text=True, capture_output=True, timeout=30)  # noqa: E731
        return gpu_mod.default_probe, None, charge_mod.host_charge_probe(runner)
    if kind == "tmux-ssh":
        runner = _ssh_runner(manifest.host["alias"])
        return (
            lambda uuid: gpu_mod.remote_probe(runner, uuid),
            lambda uuid: gpu_mod.remote_occupancy(runner, uuid),
            charge_mod.host_charge_probe(runner),
        )
    raise manifest_mod.ManifestError(f"unknown host kind {kind!r}")


def _make_adapter(manifest: manifest_mod.StageManifest):
    kind = manifest.host.get("kind")
    if kind == "synthetic":
        return adapters.SyntheticAdapter(manifest.host["run_root"])
    if kind == "local":
        return adapters.SubprocessAdapter()
    if kind == "tmux-ssh":
        return adapters.TmuxAdapter(_ssh_runner(manifest.host["alias"]))
    raise manifest_mod.ManifestError(f"unknown host kind {kind!r}")


if __name__ == "__main__":
    raise SystemExit(main())
