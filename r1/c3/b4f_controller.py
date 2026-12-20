"""§4F independent surviving controller (compute/20261219-75 add. 128 items 2, 4 and 6; Science trace r3
items 4, 6 and 7; deltas D10, D13, D14 and D16). INACTIVE.

Nothing on the launch path imports this module until Local's review and Science's recheck.

Two durable journals (``b4f_durable.DurableLog``, fsynced, hash-chained):

* the **unit journal** ``starts/<campaign_id>/unit.jsonl``, written only by the unit process through
  ``UnitLink``: begin, phase changes, one seal per arm as the arm ends, isolated arm incidents, audit fits,
  the first unit stop (later ones are incidents, never overwrites: D16), audit completion and the digest of
  the durable settlement;
* the **controller journal** ``controller.jsonl``, written only by the controller, a separate process that
  survives the unit: span begin, incidents (first cause and every later one), cuts, finalizations, span
  invalidation, the campaign STOP and the records of starts not run.

Rules (Science trace r3 items 4 and 6):

* every incident has a scope from the frozen ``CAUSE_SCOPE`` table; an unknown cause is ``span`` (uncertain);
* ``arm`` (isolated arm failure: sidecar fallback STOP, run limit, transport loss of that arm): that arm is
  missing, its charges stay, the span stays valid; the analysis blocks every affected planned complete-pair
  claim and any missing K or P suppresses the primary;
* ``unit`` (deadline, dead-man, balance, invalid telemetry, parent loss, compromised isolation, absent
  audit or settlement): the start is cut: exactly one all-missing record, cause kept;
* ``span`` (shared or uncertain impact): every start of the span is cut;
* a span with any cut start is invalid; the controller writes the campaign STOP before the next span and
  one ``not_run`` record for every later roster start. Nothing is retried or replaced;
* scoring is gated on the controller's authenticated finalization (``b4f_analysis.authenticated_finalization``),
  written only for starts of a valid span whose durable settlement shows no unit stop through settlement,
  the last audit fit included, and a complete audit. There is no blanket complete-status filter: isolated
  arm failures keep the other arms' endpoints.

Every controller step is idempotent and replayed from the journal, so a controller crash or hard kill at any
point, followed by a restart, yields the same records exactly once.

No experiment, launch, contact or spending is performed here.
"""
from __future__ import annotations

import math
import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Sequence

from r1.c3 import b4f_analysis as A
from r1.c3 import b4f_containment as CT
from r1.c3 import b4f_durable as D
from r1.c3 import b4f_ladder as L

ARMS = A.ARMS
UNIT_LOG = "b4f_unit"
CONTROLLER_LOG = "b4f_controller"
SETTLEMENT_NAME = "settlement.json"

# ---- frozen incident scope table (Science trace r3 items 4 and 6) ----
ARM_CAUSES = ("sidecar_fallback_stop", "sidecar_lost", "run_limit_hit", "proposer_transport_loss",
              "proposer_service_lost", "arm_budget_stop", "invalid_search_terminal", "arm_infrastructure_stop")
UNIT_CAUSES = ("search_deadline", "audit_deadline", "settlement_deadline", "containment_F",
               "held_card_seconds_deadline", "balance_reserve_would_be_exhausted",
               "invalid_or_untrusted_telemetry", "independent_deadman_release", "independent_deadman_lease_expiry",
               "budget_stop_overrun_attempt", "parent_loss", "isolation_compromised", "unit_error",
               "absent_audit", "absent_settlement", "settlement_mismatch", "audit_environment_refusal",
               "pre_campaign_weight_gate_stop", "unit_stopped", "pin_drift",
               # add. 129: the spellings scope_of() sees after stripping "budget_stop_" (before add. 129
               # "budget_stop_overrun_attempt" fell through to span scope), and the settle-path statuses.
               "overrun_attempt", "interrupted", "stopped",
               # add. 130 C6: the audit guard's own CPU-cap STOP inside the audit (per-unit cap, like the
               # held-card deadline; Science may reclassify).
               "audit_stop_cap_overrun")
# add. 130 C3: a group that could not be confirmed empty may still act on the card: span scope (STOP).
SPAN_CAUSES = ("shared_impact", "uncertain_impact", "occupancy_invalid", "co_tenant_on_bound_card",
               "kill_unconfirmed")
CAUSE_SCOPE = {**{c: "arm" for c in ARM_CAUSES}, **{c: "unit" for c in UNIT_CAUSES},
               **{c: "span" for c in SPAN_CAUSES}}


# add. 129 item 6 (D19): the arm services (proposer, sidecar) share the bound card across arms. A service
# loss is arm scope only when the incident demonstrates service isolation across arms; shared or
# uncertain damage is span scope, so the span is invalidated.
SERVICE_CAUSES = ("sidecar_lost", "proposer_transport_loss", "proposer_service_lost")
SERVICE_ISOLATION_KEY = "service_isolation_verified"


def _base_cause(cause: str) -> str:
    base = str(cause)
    for prefix in ("unit_stop: ", "budget_stop_", "ladder_"):
        if base.startswith(prefix):
            base = base[len(prefix):]
    return base.split(":")[0].strip()


def scope_of(cause: str) -> str:
    """Scope of a cause; prefixes such as ``budget_stop_`` and ``ladder_`` are stripped; unknown = span."""
    return CAUSE_SCOPE.get(_base_cause(cause), "span")


def incident_scope(cause: str, detail: Mapping[str, Any] | None = None) -> str:
    """Scope of one incident (D19): a service loss without ``service_isolation_verified is True`` in its
    detail is span scope; every other cause follows ``scope_of``."""
    scope = scope_of(cause)
    if scope == "arm" and _base_cause(cause) in SERVICE_CAUSES:
        if not (isinstance(detail, Mapping) and detail.get(SERVICE_ISOLATION_KEY) is True):
            return "span"
    return scope


class ControllerError(RuntimeError):
    """A controller input is inconsistent; the campaign must STOP."""


class CampaignStopped(ControllerError):
    """The campaign is stopped; no further span may begin."""


# ====================================================================== unit side

class UnitLink:
    """The unit process's durable journal (one writer). Used by ``B4FUnitRunner(controller_link=...)``."""

    def __init__(self, start_root: str | Path, *, unit_id: str, attempt_id: str,
                 ladder: L.Ladder | None = None, clock: Callable[[], float] = time.time):
        self.root = Path(start_root)
        self.unit_id = str(unit_id)
        self.attempt_id = str(attempt_id)
        self.ladder = ladder
        self.clock = clock
        self.log = D.DurableLog(self.root / "unit.jsonl", name=UNIT_LOG)
        self._first_stop: str | None = None

    def _append(self, event: str, **fields: Any) -> dict[str, Any]:
        return self.log.append(event, unit_id=self.unit_id, attempt_id=self.attempt_id,
                               t=float(self.clock()), **fields)

    def begin(self, arm_order: Sequence[str]) -> None:
        self._append("begin", arm_order=list(arm_order), pid=os.getpid())

    def phase(self, phase: str) -> None:
        self._append("phase", phase=str(phase))

    def arm_seal(self, arm: str, terminal_sha256: str | None, *, status: Any = None,
                 stop_class: Any = None, eligible: bool) -> None:
        """Durably record an arm's end before the next arm (or the audit) may begin."""
        self._append("arm_seal", arm=str(arm), terminal_sha256=terminal_sha256, status=status,
                     stop_class=stop_class, eligible=bool(eligible))

    def arm_incident(self, arm: str, cause: str, **detail: Any) -> None:
        self._append("incident", arm=str(arm), cause=str(cause), scope=incident_scope(cause, detail),
                     detail=detail)

    def audit_begin(self) -> None:
        self._append("audit_begin")

    def audit_fit(self, index: int) -> None:
        self._append("audit_fit", index=int(index))

    def audit_complete(self, audit_start_sha256: str | None, fits: int) -> None:
        self._append("audit_complete", audit_start_sha256=audit_start_sha256, fits=int(fits))

    def unit_stop(self, reason: str) -> bool:
        """Record the first unit stop; any later one is an incident. Returns True for the first."""
        reason = str(reason)
        if self._first_stop is None:
            existing = self.log.events("unit_stop")
            if existing:
                self._first_stop = existing[0]["reason"]
        if self._first_stop is None:
            self._first_stop = reason
            self._append("unit_stop", reason=reason, scope=scope_of(reason))
            return True
        if reason != self._first_stop:
            self._append("incident", arm=None, cause=reason, scope=scope_of(reason),
                         detail={"after_first_stop": self._first_stop})
        return False

    @property
    def first_stop(self) -> str | None:
        return self._first_stop

    def check(self, phase: str, now: float | None = None) -> dict[str, Any]:
        """The ladder verdict for ``phase``; a cut is recorded as the unit stop (first cause kept)."""
        if self.ladder is None:
            return {"action": "continue", "phase": phase, "ladder": None}
        verdict = L.decide(self.ladder, float(self.clock() if now is None else now), phase)
        if verdict["action"] != "continue":
            self.unit_stop("ladder_" + verdict["reason"])
        return verdict

    # ---- add. 142 Q3 (INACTIVE: no launch path pauses) ----
    def segment_paused(self, generation: int, segment_sha256: str) -> None:
        """Journal a clean pause of segment ``generation`` (nonterminal; no settlement binding)."""
        if self.log.events("unit_stop"):
            raise ControllerError("a stopped start never pauses")
        paused = [int(r["generation"]) for r in self.log.events("segment_paused")]
        resumed = [int(r["generation"]) for r in self.log.events("segment_resumed")]
        expected_live = 1 if not paused else max(paused) + 1
        if int(generation) != expected_live or (int(generation) > 1 and int(generation) not in resumed):
            raise ControllerError(f"segment_paused generation {generation} is not the live segment")
        self._append("segment_paused", generation=int(generation), segment_sha256=str(segment_sha256))

    def segment_resumed(self, generation: int, checkpoint_sha256: str) -> None:
        """Journal the re-entry of segment ``generation`` (same attempt). A second resume of one generation is a
        duplicate and refuses; so does a resume that is not the next after the last pause, or of a stopped start."""
        if self.log.events("unit_stop"):
            raise ControllerError("a stopped start is never resumed")
        if any(int(r["generation"]) == int(generation) for r in self.log.events("segment_resumed")):
            raise ControllerError(f"duplicate resume of segment generation {generation}")
        paused = [int(r["generation"]) for r in self.log.events("segment_paused")]
        if not paused or int(generation) != max(paused) + 1:
            raise ControllerError(f"segment generation {generation} does not follow the last pause")
        self._append("segment_resumed", generation=int(generation), checkpoint_sha256=str(checkpoint_sha256))

    def settlement(self, record: Mapping[str, Any]) -> str:
        """Write the unit settlement durably and journal its digest (the controller's binding)."""
        sha = D.atomic_json_durable(self.root / SETTLEMENT_NAME, record)
        self._append("settlement", status=record.get("status"), settlement_sha256=sha)
        return sha


# ====================================================================== controller side

def _proc_identity(pid: int) -> str | None:
    """add. 130 C1: pid plus start time, so a restarted controller signals only its own unit. None when no
    such process exists; "unknown" when it exists but its start time cannot be read (never matches)."""
    stat = Path(f"/proc/{int(pid)}/stat")
    if Path("/proc/self/stat").is_file():
        try:
            text = stat.read_text()
        except FileNotFoundError:
            return None
        except OSError:
            return "unknown"
        fields = text[text.rfind(")") + 2:].split()
        if fields and fields[0] == "Z":
            return None
        return f"{int(pid)}:{fields[19]}" if len(fields) > 19 else "unknown"
    try:
        res = subprocess.run(["ps", "-o", "lstart=,stat=", "-p", str(int(pid))], capture_output=True,
                             text=True, timeout=10)
    except (OSError, subprocess.SubprocessError):
        return "unknown"
    line = res.stdout.strip()
    if res.returncode != 0 or not line:
        return None
    parts = line.split()
    if parts[-1].startswith("Z"):
        return None
    return f"{int(pid)}:{' '.join(parts[:-1])}"


def _missing_record(row: Mapping[str, Any], attempt_id: str, cause: str, scope: str) -> dict[str, Any]:
    return {"campaign_id": row["campaign_id"], "task": row["task"], "start_seed": row["start_seed"],
            "audit_seeds": list(row["audit_seeds"]), "attempt_id": attempt_id,
            "arms": {arm: {"status": "MISSING", "missing_reason": str(cause), "missing_scope": scope}
                     for arm in ARMS}}


class Controller:
    """The independent surviving controller of one §4F campaign (one writer of ``controller.jsonl``)."""

    def __init__(self, root: str | Path, roster: Mapping[str, Any], *,
                 spans: Sequence[Sequence[str]] | None = None, attempt_suffix: str = "__a01",
                 clock: Callable[[], float] = time.time,
                 crash_hook: Callable[[str], None] | None = None):
        self.root = Path(root)
        self.roster = roster
        self.rows = {row["campaign_id"]: row for row in roster["starts"]}
        order = [row["campaign_id"] for row in sorted(roster["starts"], key=lambda r: r["order"])]
        self.spans = [list(s) for s in spans] if spans is not None else [[cid] for cid in order]
        flat = [cid for s in self.spans for cid in s]
        if sorted(flat) != sorted(order) or len(set(flat)) != len(flat):
            raise ControllerError("spans must partition the roster starts")
        self.span_of = {cid: i for i, s in enumerate(self.spans) for cid in s}
        self.attempt_suffix = attempt_suffix
        self.clock = clock
        self.crash_hook = crash_hook
        self.log = D.DurableLog(self.root / "controller.jsonl", name=CONTROLLER_LOG)

    # ---- journal helpers ----
    def _append(self, event: str, **fields: Any) -> dict[str, Any]:
        rec = self.log.append(event, t=float(self.clock()), **fields)
        if self.crash_hook is not None:
            self.crash_hook(event)
        return rec

    def _has(self, event: str, **match: Any) -> dict[str, Any] | None:
        for rec in self.log.events(event):
            if all(rec.get(k) == v for k, v in match.items()):
                return rec
        return None

    def attempt_of(self, cid: str) -> str:
        return cid + self.attempt_suffix

    def start_root(self, cid: str) -> Path:
        return self.root / "starts" / cid

    def unit_link(self, cid: str, *, ladder: L.Ladder | None = None,
                  clock: Callable[[], float] = time.time) -> UnitLink:
        return UnitLink(self.start_root(cid), unit_id=cid, attempt_id=self.attempt_of(cid),
                        ladder=ladder, clock=clock)

    def state(self) -> dict[str, Any]:
        recs = self.log.read()["records"]
        stop = next((r for r in recs if r["event"] == "campaign_stop"), None)
        return {"campaign_stopped": stop is not None,
                "first_cause": stop["first_cause"] if stop else None,
                "incidents": [r for r in recs if r["event"] == "incident"],
                "cut": {r["campaign_id"]: r for r in recs if r["event"] == "cut"},
                "finalized": {r["campaign_id"]: r for r in recs if r["event"] == "finalized"},
                "not_run": {r["campaign_id"]: r for r in recs if r["event"] == "not_run"},
                "spans_closed": {r["span"]: r for r in recs if r["event"] == "span_closed"}}

    # ---- incidents ----
    def incident(self, cause: str, *, cid: str | None = None, arm: str | None = None,
                 span: int | None = None, detail: Mapping[str, Any] | None = None) -> dict[str, Any]:
        if span is None and cid is not None:
            span = self.span_of[cid]
        return self._append("incident", cause=str(cause), scope=incident_scope(cause, detail),
                            campaign_id=cid, arm=arm, span=span, detail=dict(detail or {}))

    # ---- spans ----
    def begin_span(self, span: int) -> None:
        if self._has("campaign_stop"):
            raise CampaignStopped(f"campaign stopped: {self.state()['first_cause']}")
        if span != 0 and not self._has("span_closed", span=span - 1):
            raise ControllerError("spans run in order; the previous span is not closed")
        if not self._has("span_begin", span=span):
            self._append("span_begin", span=span, starts=list(self.spans[span]))

    # ---- supervising one unit process ----
    def supervise(self, cid: str, argv: Sequence[str], ladder: L.Ladder, *,
                  env: Mapping[str, str] | None = None, poll_s: float = L.CONTROLLER_POLL_S,
                  release: Callable[[str, str], Mapping[str, Any]] | None = None,
                  guard_state_path: str | Path | None = None) -> dict[str, Any]:
        """Run the unit in its own session, enforce the ladder against its journal, kill its whole process
        group on a cut (a hung request is never awaited), call ``release`` and finalize the start.

        ``guard_state_path`` (add. 129 item 4): the unit's durable ``B4FBudgetGuard`` state. After a cut or a
        unit death that left the admission active, the controller persists the STOP and settles the charge
        there (``recover_dead_unit``), so no held card-second is lost with the unit process."""
        if self._has("cut", campaign_id=cid) or self._has("start_settled", campaign_id=cid):
            if guard_state_path is not None:
                self.recover_guard(cid, guard_state_path)
            return self.finalize_start(cid)
        self._require_runnable(cid)
        spawned = self._has("unit_spawned", campaign_id=cid)
        if spawned is not None and not self._has("unit_exited", campaign_id=cid):
            # add. 130 C1: the controller died while this unit ran. Never re-spawn (no replacement): kill and
            # confirm the journaled group, then cut the start as a parent loss.
            out = self._recover_interrupted(cid, spawned, release=release)
            if guard_state_path is not None:
                out["guard"] = self.recover_guard(cid, guard_state_path)
            return out
        if spawned is not None:
            # unit_exited is journaled but the decision is not (crash between the two): decide now.
            out = {"campaign_id": cid, "recovered": "decision_after_exit", "finalize": self.finalize_start(cid)}
            if guard_state_path is not None:
                out["guard"] = self.recover_guard(cid, guard_state_path)
            return out
        link = UnitLink(self.start_root(cid), unit_id=cid, attempt_id=self.attempt_of(cid))
        self.start_root(cid).mkdir(parents=True, exist_ok=True)
        proc = subprocess.Popen(list(argv), start_new_session=True,
                                env=dict(os.environ, **dict(env or {})))
        self._append("unit_spawned", campaign_id=cid, pid=proc.pid, identity=_proc_identity(proc.pid),
                     ladder=ladder.to_json())
        verdict: dict[str, Any] | None = None
        crossed = killed = confirmed = kill = None
        cleanup = None
        while True:
            rc = proc.poll()
            if rc is not None:
                break
            now = float(self.clock())
            phase = self._unit_phase(link)
            if phase == "settled":
                # add. 130 L2: the durable settlement governs. A process still alive after the settle cut is
                # exit cleanup (release is already confirmed by the settlement), never a cause of the start.
                if now >= min(ladder.settle_cut, ladder.F):
                    cleanup = {"at": now, "kill": self._kill_group(proc)}
                    rc = proc.returncode
                    self._append("exit_cleanup", campaign_id=cid, returncode=rc, kill=cleanup["kill"])
                    break
                time.sleep(poll_s)
                continue
            v = L.decide(ladder, now, phase)
            if v["action"] != "continue":
                verdict, crossed = v, now
                cause = ("containment_F" if v["action"] == "hard_kill" else v["reason"])
                self.incident(cause, cid=cid, detail={"phase": phase, "late_s": v.get("late_s")})
                killed = float(self.clock())
                kill = self._kill_group(proc)
                confirmed = float(self.clock())
                rc = proc.returncode
                if not kill.get("group_empty_confirmed"):
                    # add. 130 C3: never release while a group member may live; record and STOP (span scope:
                    # the surviving member is containment's job at F), never raise.
                    self.incident("kill_unconfirmed", cid=cid, detail={"kill": kill})
                    self._append("release", campaign_id=cid, cause=cause, result={"released": False,
                                 "skipped": "group not confirmed empty"}, confirmed_at=None)
                elif release is not None:
                    result = dict(release(cid, cause) or {})
                    self._append("release", campaign_id=cid, cause=cause, result=result,
                                 confirmed_at=float(self.clock()) if result.get("released") else None)
                break
            time.sleep(poll_s)
        out = {"campaign_id": cid, "returncode": rc, "verdict": verdict,
               "deadline_crossed_at": crossed, "kill_started_at": killed, "exit_confirmed_at": confirmed}
        if cleanup is not None:
            out["exit_cleanup"] = cleanup
        if crossed is not None:
            out["kill"] = kill
            deadline = (ladder.search_deadline if verdict["reason"] == "search_deadline" else
                        ladder.audit_deadline if verdict["reason"] == "audit_deadline" else
                        ladder.settle_cut if verdict["reason"] == "settlement_deadline" else ladder.F)
            out["delta_measured_s"] = round(confirmed - deadline, 6)
        self._append("unit_exited", campaign_id=cid, returncode=rc,
                     killed_by_controller=crossed is not None, exit_cleanup=cleanup is not None,
                     group_empty_confirmed=(kill or {}).get("group_empty_confirmed") if crossed else None,
                     delta_measured_s=out.get("delta_measured_s"))
        if crossed is None and cleanup is None and rc not in (0, None):
            if not (self.start_root(cid) / SETTLEMENT_NAME).is_file():
                self.incident("parent_loss" if rc < 0 else "unit_error", cid=cid, detail={"returncode": rc})
        out["finalize"] = self.finalize_start(cid)
        if guard_state_path is not None:
            out["guard"] = self.recover_guard(cid, guard_state_path)
        return out

    # ---- add. 130 C2: no start after the campaign STOP, outside the open span, or recorded not_run ----
    def _require_runnable(self, cid: str) -> None:
        if cid not in self.span_of:
            raise ControllerError(f"{cid}: not a roster start")
        if self._has("campaign_stop"):
            raise CampaignStopped(f"campaign stopped: {self.state()['first_cause']}; {cid} is not run")
        if self._has("not_run", campaign_id=cid):
            raise ControllerError(f"{cid} is recorded not_run")
        span = self.span_of[cid]
        if not self._has("span_begin", span=span) or self._has("span_closed", span=span):
            raise ControllerError(f"{cid}: its span {span} is not the open span")

    # ---- add. 130 C1: a unit whose controller died while it ran ----
    def _recover_interrupted(self, cid: str, spawned: Mapping[str, Any], *,
                             release: Callable[[str, str], Mapping[str, Any]] | None) -> dict[str, Any]:
        pid = int(spawned["pid"])
        journaled = spawned.get("identity")
        live = _proc_identity(pid)
        if live is None:
            # The leader is gone. While any member of its group lives, the pgid cannot be reused, so a live
            # group with this pgid is ours: kill and confirm it.
            kill = {"pgid": pid, "leader_gone": True, "group_empty_confirmed": not self._group_alive(pid)}
            if not kill["group_empty_confirmed"]:
                kill = dict(kill, **self._kill_pgid(pid))
        elif journaled not in (None, "unknown") and live == journaled:
            kill = self._kill_pgid(pid)
        else:
            # The pid is alive but is not (provably) our unit: never signal it. Containment F covers a
            # survivor; the start is cut and the span cannot be shown clean.
            kill = {"pgid": pid, "identity_mismatch": True, "journaled": journaled, "live": live,
                    "group_empty_confirmed": False}
        cause = "parent_loss"
        self.incident(cause, cid=cid, detail={"controller_restart": True, "kill": kill})
        if not kill.get("group_empty_confirmed"):
            self.incident("kill_unconfirmed", cid=cid, detail={"kill": kill})
            self._append("release", campaign_id=cid, cause=cause,
                         result={"released": False, "skipped": "group not confirmed empty"}, confirmed_at=None)
        elif release is not None:
            result = dict(release(cid, cause) or {})
            self._append("release", campaign_id=cid, cause=cause, result=result,
                         confirmed_at=float(self.clock()) if result.get("released") else None)
        self._append("unit_exited", campaign_id=cid, returncode=None, killed_by_controller=True,
                     recovered_after_restart=True, group_empty_confirmed=kill.get("group_empty_confirmed"))
        return {"campaign_id": cid, "recovered": "interrupted", "kill": kill, "finalize": self.finalize_start(cid)}

    # ---- add. 129 item 4: durable recovery of the guard state and charge of a dead or cut unit ----
    def recover_guard(self, cid: str, guard_state_path: str | Path) -> dict[str, Any]:
        """Idempotent: settle a still-active admission of ``cid`` in the durable guard state (STOP first,
        charge to the controller-confirmed release or the charge bound) and journal it once."""
        done = self._has("guard_recovered", campaign_id=cid)
        if done:
            return done
        from r1.c3 import b4f_guards as G  # noqa: PLC0415 - the guards never import the controller
        guard = G.B4FBudgetGuard(guard_state_path)
        cut = self._has("cut", campaign_id=cid)
        rel = self._has("release", campaign_id=cid)
        cause = cut["first_cause"] if cut else "unit_exited_with_active_admission"
        res = guard.recover_dead_unit(cid, cause=cause,
                                      release_confirmed_at=(rel or {}).get("confirmed_at"),
                                      release_result=(rel or {}).get("result"))
        if not res["recovered"] and not res.get("already_settled"):
            return {"campaign_id": cid, "recovered": False, "reason": res.get("reason")}
        settlement = res["settlement"]
        return self._append("guard_recovered", campaign_id=cid, recovered_now=bool(res["recovered"]),
                            cause=cause, charged_card_seconds=settlement.get("charged_card_seconds"),
                            status=settlement.get("status"), uncertain=settlement.get("uncertain"),
                            guard_first_stop_reason=guard.state.get("first_stop_reason"))

    @staticmethod
    def _unit_phase(link: UnitLink) -> str:
        try:
            recs = link.log.read()["records"]
        except D.DurabilityError:
            return "search"
        events = [r["event"] for r in recs]
        if "settlement" in events:
            return "settled"  # add. 130 L2: the controller treats a journaled settlement as final
        if "audit_complete" in events:
            return "settle"
        if "audit_begin" in events:
            return "audit"
        return "search"

    @staticmethod
    def _group_members(pgid: int) -> list[int] | None:
        """Live (non-zombie) members of process group ``pgid``; None if they cannot be listed."""
        proc = Path("/proc")
        if proc.is_dir() and (proc / "self" / "stat").is_file():
            out = []
            for d in proc.iterdir():
                if not d.name.isdigit():
                    continue
                try:
                    stat = (d / "stat").read_text()
                except OSError:
                    continue
                fields = stat[stat.rfind(")") + 2:].split()
                if len(fields) > 2 and int(fields[2]) == pgid and fields[0] != "Z":
                    out.append(int(d.name))
            return out
        try:
            res = subprocess.run(["ps", "-A", "-o", "pid=,pgid=,stat="], capture_output=True, text=True,
                                 timeout=10)
        except (OSError, subprocess.SubprocessError):
            return None
        if res.returncode != 0:
            return None
        out = []
        for line in res.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[1].isdigit() and int(parts[1]) == pgid and not parts[2].startswith("Z"):
                out.append(int(parts[0]))
        return out

    @classmethod
    def _group_alive(cls, pgid: int) -> bool:
        try:
            os.killpg(pgid, 0)
        except ProcessLookupError:
            return False
        except PermissionError:
            pass
        members = cls._group_members(pgid)
        return True if members is None else bool(members)

    @classmethod
    def _sigkill_group(cls, pgid: int) -> None:
        try:
            os.killpg(pgid, signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            for pid in cls._group_members(pgid) or []:
                try:
                    os.kill(pid, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass

    @classmethod
    def _kill_pgid(cls, pgid: int, leader: subprocess.Popen | None = None) -> dict[str, Any]:
        """TERM the whole process group; as soon as the leader has exited (or after GRACE_S) SIGKILL the
        group anyway (add. 130 C3: a TERM-ignoring member must not outlive the leader), then confirm the
        group empty within ESCALATION_S. Bounded by GRACE_S + ESCALATION_S (< delta). Never raises: an
        unconfirmed group is returned as such and the caller records it and STOPs."""
        out: dict[str, Any] = {"pgid": pgid, "escalated": False}
        try:
            os.killpg(pgid, signal.SIGTERM)
        except (ProcessLookupError, PermissionError):
            pass

        def leader_done() -> bool:
            if leader is None:
                return _proc_identity(pgid) is None
            leader.poll()
            return leader.returncode is not None

        deadline = time.monotonic() + CT.GRACE_S
        while time.monotonic() < deadline and not leader_done():
            time.sleep(0.02)
        out["leader_exited_on_term"] = leader_done()
        if cls._group_alive(pgid):
            out["escalated"] = True
            cls._sigkill_group(pgid)
            deadline = time.monotonic() + CT.ESCALATION_S
            while time.monotonic() < deadline:
                if leader is not None:
                    leader.poll()
                if not cls._group_alive(pgid) and (leader is None or leader.returncode is not None):
                    break
                cls._sigkill_group(pgid)
                time.sleep(0.02)
        if leader is not None and leader.returncode is None:
            try:
                leader.wait(timeout=0.2)
            except subprocess.TimeoutExpired:
                pass
        out["group_empty_confirmed"] = (not cls._group_alive(pgid)
                                        and (leader is None or leader.returncode is not None))
        return out

    @classmethod
    def _kill_group(cls, proc: subprocess.Popen) -> dict[str, Any]:
        return cls._kill_pgid(proc.pid, proc)

    # ---- per-start decision (idempotent) ----
    def _unit_view(self, cid: str) -> dict[str, Any]:
        link = UnitLink(self.start_root(cid), unit_id=cid, attempt_id=self.attempt_of(cid))
        view: dict[str, Any] = {"torn_tail": False, "damaged": None}
        try:
            got = link.log.read()
            recs, view["torn_tail"] = got["records"], got["torn_tail"]
        except D.DurabilityError as exc:
            recs, view["damaged"] = [], str(exc)
        view["records"] = recs
        view["begun"] = any(r["event"] == "begin" for r in recs)
        view["unit_stop"] = next((r for r in recs if r["event"] == "unit_stop"), None)
        view["incidents"] = [r for r in recs if r["event"] == "incident"]
        view["seals"] = {r["arm"]: r for r in recs if r["event"] == "arm_seal"}
        view["audit_complete"] = next((r for r in recs if r["event"] == "audit_complete"), None)
        view["audit_fits"] = sum(1 for r in recs if r["event"] == "audit_fit")
        view["settlement_event"] = next((r for r in recs if r["event"] == "settlement"), None)
        path = self.start_root(cid) / SETTLEMENT_NAME
        view["settlement"] = None
        if path.is_file():
            try:
                view["settlement"] = D.read_json_strict(path)
            except D.DurabilityError as exc:
                view["damaged"] = view["damaged"] or str(exc)
        return view

    def _unit_causes(self, cid: str, view: Mapping[str, Any]) -> list[tuple[float, str, str]]:
        """All unit- or span-scope causes for one start, in time order: (t, cause, scope)."""
        causes: list[tuple[float, str, str]] = []
        for rec in self.log.events("incident"):
            if rec.get("campaign_id") == cid and rec["scope"] in ("unit", "span"):
                causes.append((rec["t"], rec["cause"], rec["scope"]))
        if view["damaged"]:
            causes.append((float("inf"), "uncertain_impact", "span"))
        stop = view["unit_stop"]
        if stop is not None:
            causes.append((stop["t"], stop["reason"], "unit" if scope_of(stop["reason"]) != "span" else "span"))
        for rec in view["incidents"]:
            if rec["scope"] in ("unit", "span"):
                causes.append((rec["t"], rec["cause"], rec["scope"]))
        settlement, event = view["settlement"], view["settlement_event"]
        if view["audit_complete"] is None:
            causes.append((float("inf"), "absent_audit", "unit"))
        if settlement is None or event is None:
            causes.append((float("inf"), "absent_settlement", "unit"))
        else:
            if event.get("settlement_sha256") != D.sha256_doc(settlement):
                causes.append((float("inf"), "settlement_mismatch", "unit"))
            stopped = A.unit_stop_through_settlement(settlement)
            if stopped is not None:
                causes.append((event["t"], stopped, "unit" if scope_of(stopped) != "span" else "span"))
            # add. 130 C5: a unit error recorded in the settlement (e.g. after audit_complete) is a unit-scope
            # cause; the frozen analysis is unchanged, the controller never finalizes such a start.
            evidence = settlement.get("evidence") if isinstance(settlement.get("evidence"), Mapping) else {}
            error = settlement.get("error") or evidence.get("error")
            if error:
                causes.append((event["t"], "unit_error", "unit"))
        causes.sort(key=lambda c: c[0])
        return causes

    def finalize_start(self, cid: str) -> dict[str, Any]:
        """Decide one started unit once: ``cut`` (one all-missing record, first cause kept) or
        ``start_settled`` (scorable candidate; finalized only when its span closes valid)."""
        existing = self._has("cut", campaign_id=cid) or self._has("start_settled", campaign_id=cid)
        if existing:
            return existing
        view = self._unit_view(cid)
        causes = self._unit_causes(cid, view)
        if causes:
            first = causes[0]
            return self._append(
                "cut", campaign_id=cid, attempt_id=self.attempt_of(cid), first_cause=first[1], scope=first[2],
                # add. 130 C4: the time of the first cause orders the span's first cause (None: no time).
                first_cause_t=first[0] if math.isfinite(first[0]) else None,
                causes=[c[1] for c in causes],
                arm_seals={a: s.get("terminal_sha256") for a, s in view["seals"].items()},
                audit_fits=view["audit_fits"],
                record=_missing_record(self.rows[cid], self.attempt_of(cid), first[1], first[2]))
        isolated = [{"arm": r.get("arm"), "cause": r["cause"]} for r in view["incidents"] if r["scope"] == "arm"]
        return self._append(
            "start_settled", campaign_id=cid, attempt_id=self.attempt_of(cid),
            settlement_sha256=view["settlement_event"]["settlement_sha256"],
            settlement_status=view["settlement"].get("status"),
            arm_seals={a: s.get("terminal_sha256") for a, s in view["seals"].items()},
            isolated_arm_incidents=isolated, audit_fits=view["audit_fits"])

    def close_span(self, span: int) -> dict[str, Any]:
        """Close one span (idempotent): invalidate it on any cut start or span-scope incident, then write the
        campaign STOP and the not-run records; otherwise finalize its settled starts."""
        done = self._has("span_closed", span=span)
        if done:
            return done
        if not self._has("span_begin", span=span):
            raise ControllerError(f"span {span} was never begun")  # add. 130 C2
        starts = self.spans[span]
        for cid in starts:
            if not (self._has("cut", campaign_id=cid) or self._has("start_settled", campaign_id=cid)):
                self.finalize_start(cid)
        span_incidents = [r for r in self.log.events("incident")
                          if r.get("span") == span and r["scope"] == "span"]
        cuts = [self._has("cut", campaign_id=cid) for cid in starts]
        cut_causes = [(c["first_cause_t"] if c.get("first_cause_t") is not None else c["t"], c["first_cause"])
                      for c in cuts if c]
        span_causes = [(r["t"], r["cause"]) for r in span_incidents]
        all_causes = sorted(cut_causes + span_causes)
        valid = not all_causes
        if not valid:
            first = all_causes[0][1]
            for cid in starts:
                if not self._has("cut", campaign_id=cid):
                    cause = f"span_invalidated: {first}"
                    self._append("cut", campaign_id=cid, attempt_id=self.attempt_of(cid), first_cause=cause,
                                 scope="span", causes=[cause],
                                 record=_missing_record(self.rows[cid], self.attempt_of(cid), cause, "span"))
            if not self._has("span_invalid", span=span):
                self._append("span_invalid", span=span, first_cause=first, causes=[c[1] for c in all_causes])
            if not self._has("campaign_stop"):
                self._append("campaign_stop", first_cause=first, span=span)
            later = [cid for s in self.spans[span + 1:] for cid in s]
            for cid in later:
                if not self._has("not_run", campaign_id=cid):
                    cause = f"campaign_stop: {first}"
                    self._append("not_run", campaign_id=cid, first_cause=cause,
                                 record=_missing_record(self.rows[cid], self.attempt_of(cid), cause, "campaign"))
        else:
            for cid in starts:
                settled = self._has("start_settled", campaign_id=cid)
                if not self._has("finalized", campaign_id=cid):
                    fin = {"schema": A.FINALIZATION_SCHEMA, "unit_id": cid, "attempt_id": self.attempt_of(cid),
                           "settlement_sha256": settled["settlement_sha256"], "scorable": True,
                           "unit_stop": None, "audit_complete": True, "span_valid": True, "span": span,
                           "controller_head": self.log.read()["head"]}
                    fin["finalization_sha256"] = D.sha256_doc(fin)
                    self._append("finalized", campaign_id=cid, finalization=fin)
        return self._append("span_closed", span=span, valid=valid)

    # ---- add. 129 item 4: a span found invalid after it closed valid ----
    def late_span_invalidation(self, span: int, cause: str, *, onset_t: float,
                               detail: Mapping[str, Any] | None = None) -> dict[str, Any]:
        """A span-scope cause whose onset lies inside an already closed (valid) span, e.g. late occupancy
        evidence (missing-data rule r3 item 4: needs independent onset evidence; a clean poll is not enough).

        Idempotent. Writes, in order: the incident; ``finalization_revoked`` and a ``cut`` (all-missing
        record, ``span_invalidated_late``) for every start of that span; ``span_invalid``; the campaign
        STOP (if none yet); a ``not_run`` record for every later roster start not yet started. Starts of
        later spans that already closed keep their own verdicts. Revoked finalizations are never scored."""
        closed = self._has("span_closed", span=span)
        if not closed:
            raise ControllerError(f"span {span} is not closed; use incident() and close_span()")
        if scope_of(cause) != "span":
            raise ControllerError(f"late invalidation needs a span-scope cause, got {cause!r}")
        begun = self._has("span_begin", span=span)
        if onset_t is None or not (begun["t"] <= float(onset_t) <= closed["t"]):
            raise ControllerError("late invalidation needs onset evidence inside the span")
        if not self._has("incident", span=span, cause=str(cause), late=True):
            self._append("incident", cause=str(cause), scope="span", campaign_id=None, arm=None, span=span,
                         late=True, onset_t=float(onset_t), detail=dict(detail or {}))
        why = f"span_invalidated_late: {cause}"
        for cid in self.spans[span]:
            if self._has("finalized", campaign_id=cid) and not self._has("finalization_revoked", campaign_id=cid):
                self._append("finalization_revoked", campaign_id=cid, cause=why)
            if not self._has("cut", campaign_id=cid):
                self._append("cut", campaign_id=cid, attempt_id=self.attempt_of(cid), first_cause=why,
                             scope="span", causes=[why], late=True,
                             record=_missing_record(self.rows[cid], self.attempt_of(cid), why, "span"))
        rec = self._has("span_invalid", span=span) or self._append("span_invalid", span=span, first_cause=why,
                                                                   causes=[why], late=True)
        if not self._has("campaign_stop"):
            self._append("campaign_stop", first_cause=why, span=span)
        for later in self.spans[span + 1:]:
            for cid in later:
                started = (self._has("unit_spawned", campaign_id=cid) or self._has("cut", campaign_id=cid)
                           or self._has("start_settled", campaign_id=cid))
                if not started and not self._has("not_run", campaign_id=cid):
                    c = f"campaign_stop: {why}"
                    self._append("not_run", campaign_id=cid, first_cause=c,
                                 record=_missing_record(self.rows[cid], self.attempt_of(cid), c, "campaign"))
        return rec

    # ---- outputs for the frozen analysis ----
    def _revoked(self) -> set[str]:
        return {r["campaign_id"] for r in self.log.events("finalization_revoked")}

    def finalizations(self) -> dict[str, Any]:
        revoked = self._revoked()
        return {cid: rec["finalization"] for cid, rec in self.state()["finalized"].items() if cid not in revoked}

    def settlements(self) -> dict[str, Any]:
        out = {}
        for cid in self.finalizations():
            out[cid] = D.read_json_strict(self.start_root(cid) / SETTLEMENT_NAME)
        return out

    def audit_records(self, audit_records: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
        """One analysis record per roster start, in roster order: the unit's audit record for a finalized
        start; the controller's all-missing record for a cut or not-run start. A start that is neither
        (campaign incomplete) refuses: the analysis never runs on an open campaign."""
        st = self.state()
        out = []
        revoked = self._revoked()
        for row in sorted(self.roster["starts"], key=lambda r: r["order"]):
            cid = row["campaign_id"]
            live_final = cid in st["finalized"] and cid not in revoked
            # add. 130 C2: contradictory records are a controller error, never resolved by precedence.
            if live_final and (cid in st["not_run"] or cid in st["cut"]):
                raise ControllerError(f"{cid}: finalized and also {'not_run' if cid in st['not_run'] else 'cut'}")
            if cid in st["cut"] and cid in st["not_run"]:
                raise ControllerError(f"{cid}: both cut and not_run")
            if live_final:
                if cid not in audit_records:
                    raise ControllerError(f"{cid}: finalized but no audit record supplied")
                out.append(dict(audit_records[cid]))
            elif cid in st["cut"]:
                out.append(dict(st["cut"][cid]["record"]))
            elif cid in st["not_run"]:
                out.append(dict(st["not_run"][cid]["record"]))
            else:
                raise ControllerError(f"{cid}: campaign not closed (no finalization, cut or not-run record)")
        return out


def analyze_exclusive(ctl: Controller, audit_records: Mapping[str, Mapping[str, Any]],
                      scoring_config: Mapping[str, Any], task_scales: Mapping[str, Any]) -> dict[str, Any]:
    """add. 129 item 4: the ONLY analysis entry on the exclusive path. It always passes the controller's
    settlements and authenticated finalizations (revoked ones excluded), so no start scores without them;
    cut, late-invalidated and not-run starts enter as the controller's all-missing records. The frozen
    ``b4f_analysis`` (digest unchanged by add. 129) does the scoring."""
    starts = ctl.audit_records(audit_records)
    audits = {"schema": A.AUDITS_SCHEMA, "starts": starts}
    return A.analyze(audits, ctl.roster, scoring_config, task_scales,
                     settlements=ctl.settlements(), finalizations=ctl.finalizations())


def counts(records: Iterable[Mapping[str, Any]]) -> dict[str, int]:
    out: dict[str, int] = {}
    for rec in records:
        out[rec["event"]] = out.get(rec["event"], 0) + 1
    return out
