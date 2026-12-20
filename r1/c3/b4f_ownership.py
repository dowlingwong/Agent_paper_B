"""§4F start ownership, eviction classification and aggregate admission: CPU prototype (Local -83 batch 2).

INACTIVE.  Nothing in the launch, runner, executor, controller, ladder or proof paths imports this module.  It
opens no lease, GPU, socket, scheduler or protected read.  It exists so the CPU tests can exercise one explicit
protocol for owner decision B4F-A100-20 item 2 and the Science A100 ruling items 8–10.  Any execution change
needs an independent technical review and a Science review first.

1. **One durable atomic claim per start, across lanes and routes** (``OwnershipRegistry.acquire``).  Under one
   registry lock the start's generation is incremented durably *before* the claim is published with O_EXCL, so
   two claimants can never hold the same start and a crash between the two steps only skips a generation.
2. **Fenced ownership.**  Every durable write for a start presents its lease; a lease whose generation is not
   the current one, or whose claim is not active, is refused (``check``, ``guarded_append``,
   ``fenced_write_checkpoint``).  A late completion of an evicted owner is therefore refused, not merged.
3. **Fencing a lost owner** (``fence_out``) needs evidence that the old owner can no longer act (terminated or
   hand-back verified).  Without it: STOP.
4. **Release / route switch** (``release`` then ``acquire``) only with reconciled unstarted work (queues,
   pending submissions, leases, receipts, charges) and only to the next route of the prebound order.
5. **Uncontrolled restart and requeue are disabled** (``on_scheduler_requeue`` always STOPs).
6. **Eviction** (``classify_eviction``) qualifies as a pause only between decisions, at exactly the published
   checkpoint boundary, with no subsequent effects (no further commits, no pending guard, no late completion)
   and a verified hand-back.  Anything else is a STOP.
7. **Aggregate admission** (``AggregateAdmission``): before dispatch, one atomic reservation per start of its
   worst-case outstanding liability (queued work, startup, pauses, restore, eviction, hand-back and the run),
   checked against the global cap together with every other lane's reservations and the charges already made.
   A start never holds two reservations; a route switch transfers it.  Actual charges are counted once.

add. 10 (Compute review fb3558f5e, M2-M5; every change fails closed):

- M2: ``classify_eviction`` requires all six observations; a missing one is a STOP (``observation_incomplete``).
- M3: after ``fence_out`` the start is re-acquired only once ``record_fence_reconciliation`` has logged the
  reconciled queues, execution and eviction histories, leases, charges, receipts and terminal state.
- M4: ``AggregateAdmission.cancel`` takes the caller's generation, refuses a mismatch, and refuses a start with
  any recorded execution (``record_execution``) or any transfer.
- M5: **one authority host.**  The registry and the admission ledger are bound to one declared host when they are
  created (``AUTHORITY`` file); every operation from another host, or with another declared host, is refused
  (``not_authority_host``).  ``flock`` is atomic only among processes on that host and file system; remote lanes
  (Ada, TOpAS) must ask the authority host, never open the directory over NFS.  The fence binds only writes that
  go through ``guarded_append`` / ``fenced_write_checkpoint``: the harness appends its ledger and events directly
  (I6), so a fenced-out harness process is NOT stopped by the fence.  Containment, the kill and the verified
  hand-back must ensure that; this module cannot.
"""
from __future__ import annotations

import fcntl
import json
import math
import os
import socket
from contextlib import contextmanager
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterator, Mapping, Sequence

from r1.c3 import b4f_checkpoint as CK
from r1.c3.b4f_checkpoint import CheckpointStop

CLAIM_SCHEMA = "b4f_start_claim/v0-proto"
ADMISSION_SCHEMA = "b4f_aggregate_admission/v0-proto"
RECONCILE_KEYS = ("queues_reconciled", "pending_submissions_zero", "leases_released", "receipts_reconciled",
                  "charges_reconciled")
FENCE_EVIDENCE = ("old_owner_terminated", "handback_verified")
# M3: re-entry after a fence needs the release reconciliation plus the histories and the terminal state (ruling Q3).
FENCE_RECONCILE_KEYS = RECONCILE_KEYS + ("execution_history_reconciled", "eviction_history_reconciled",
                                         "terminal_state_checked")
# M2: every field ``classify_eviction`` reads, each from the durable files after the eviction.
EVICTION_OBSERVATION_KEYS = ("ledger_records", "ledger_sha256", "pending_guards", "commit_events_after_boundary",
                             "late_completion", "handback_verified")
AUTHORITY_SCHEMA = "b4f_authority_host/v0-proto"
LIABILITY_COMPONENTS = ("queued", "startup", "pauses", "restore", "eviction", "handback", "run")


@contextmanager
def _locked(path: Path) -> Iterator[None]:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(path), os.O_RDWR | os.O_CREAT, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        yield
    finally:
        fcntl.flock(fd, fcntl.LOCK_UN)
        os.close(fd)


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _bind_authority(path: Path, *, authority_host: str, this_host: str | None) -> str:
    """M5: bind a registry / admission ledger to one declared authority host and refuse every other host."""
    if not isinstance(authority_host, str) or not authority_host.strip():
        raise CheckpointStop("authority_host_undeclared", str(path))
    here = socket.gethostname() if this_host is None else str(this_host)
    if here != authority_host:
        raise CheckpointStop("not_authority_host", f"this host {here!r} is not the authority host {authority_host!r}")
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        # Publish complete contents atomically: a concurrent reader sees no file or the whole file, never a
        # partly written one (link(2) fails if the name exists, so the first publisher wins).
        tmp = path.with_name(f".{path.name}.{os.getpid()}.{os.urandom(4).hex()}")
        fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            os.write(fd, CK.canonical({"schema": AUTHORITY_SCHEMA, "authority_host": authority_host}))
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.link(tmp, path)
        except FileExistsError:
            pass
        finally:
            os.unlink(tmp)
        CK._fsync_dir(path.parent)
    try:
        bound = _read_json(path)["authority_host"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise CheckpointStop("authority_unreadable", f"{path}: {type(exc).__name__}") from exc
    if bound != authority_host:
        raise CheckpointStop("not_authority_host", f"{path} is bound to {bound!r}, not {authority_host!r}")
    return here


@dataclass(frozen=True)
class Lease:
    start_id: str
    route: str
    lane: str
    owner: str
    generation: int


# ----------------------------------------------------------------------------- ownership

class OwnershipRegistry:
    """Durable claims for starts shared by every lane and route (one registry per campaign)."""

    def __init__(self, root: str | Path, *, prebound_routes: Mapping[str, Sequence[str]], authority_host: str,
                 this_host: str | None = None):
        self.root = Path(root)
        self.prebound = {k: tuple(v) for k, v in prebound_routes.items()}
        self.authority_host = authority_host
        self._this_host = this_host
        self.root.mkdir(parents=True, exist_ok=True)
        _bind_authority(self.root / "AUTHORITY", authority_host=authority_host, this_host=this_host)
        (self.root / "claims").mkdir(parents=True, exist_ok=True)
        (self.root / "generations").mkdir(parents=True, exist_ok=True)
        (self.root / "history").mkdir(parents=True, exist_ok=True)

    def _lock(self):
        # M5: re-checked on every operation, so a registry directory reached from another host is refused.
        _bind_authority(self.root / "AUTHORITY", authority_host=self.authority_host, this_host=self._this_host)
        return _locked(self.root / ".lock")

    def _claim_path(self, start_id: str) -> Path:
        return self.root / "claims" / f"{start_id}.json"

    def generation(self, start_id: str) -> int:
        p = self.root / "generations" / start_id
        return int(p.read_text()) if p.is_file() else 0

    def active_claim(self, start_id: str) -> dict[str, Any] | None:
        p = self._claim_path(start_id)
        return _read_json(p) if p.is_file() else None

    def _history(self, start_id: str) -> list[dict[str, Any]]:
        p = self.root / "history" / f"{start_id}.jsonl"
        if not p.is_file():
            return []
        return [json.loads(x) for x in p.read_text().splitlines() if x.strip()]

    def _log(self, start_id: str, rec: Mapping[str, Any]) -> None:
        p = self.root / "history" / f"{start_id}.jsonl"
        with open(p, "ab") as fh:
            fh.write(CK.canonical(dict(rec)) + b"\n")
            fh.flush()
            os.fsync(fh.fileno())
        CK._fsync_dir(p.parent)

    def acquire(self, start_id: str, *, route: str, lane: str, owner: str,
                inject_fault: str | None = None) -> Lease:
        if start_id not in self.prebound:
            raise CheckpointStop("start_not_in_roster", start_id)
        routes = self.prebound[start_id]
        with self._lock():
            if self.active_claim(start_id) is not None:
                raise CheckpointStop("duplicate_claim", f"{start_id} is held: {self.active_claim(start_id)}")
            hist = self._history(start_id)
            ended = [h for h in hist if h["event"] in ("released", "fenced")]
            if any(h.get("terminal") for h in ended):
                raise CheckpointStop("terminal_stop", f"{start_id} ended with a terminal STOP")
            if ended:
                last = ended[-1]
                prev_route = last["route"]
                if route != prev_route:
                    if last["event"] != "released" or not last.get("route_switch_allowed"):
                        raise CheckpointStop("route_switch_unreconciled", f"{prev_route} -> {route}")
                    nxt = routes[routes.index(prev_route) + 1] if routes.index(prev_route) + 1 < len(routes) else None
                    if route != nxt:
                        raise CheckpointStop("route_not_prebound", f"{prev_route} -> {route}; prebound {routes}")
                if last["event"] == "fenced":  # M3: no re-entry after a fence without a logged reconciliation
                    after = hist[hist.index(last) + 1:]
                    if not any(h["event"] == "fence_reconciled" and h.get("generation") == last["generation"]
                               for h in after):
                        raise CheckpointStop("fence_unreconciled",
                                             f"{start_id}: generation {last['generation']} was fenced; "
                                             f"record_fence_reconciliation first")
            elif route != routes[0]:
                raise CheckpointStop("route_not_prebound", f"first route must be {routes[0]}")
            gen = self.generation(start_id) + 1
            CK.atomic_replace(self.root / "generations" / start_id, str(gen).encode())
            if inject_fault == "after_generation":
                raise CheckpointStop("injected_fault", "crash after the generation bump, before the claim")
            claim = {"schema": CLAIM_SCHEMA, "start_id": start_id, "route": route, "lane": lane, "owner": owner,
                     "generation": gen, "pid": os.getpid()}
            fd = os.open(str(self._claim_path(start_id)), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            try:
                os.write(fd, CK.canonical(claim))
                os.fsync(fd)
            finally:
                os.close(fd)
            CK._fsync_dir(self._claim_path(start_id).parent)
            self._log(start_id, {"event": "claimed", **claim})
        return Lease(start_id=start_id, route=route, lane=lane, owner=owner, generation=gen)

    def check(self, lease: Lease) -> None:
        claim = self.active_claim(lease.start_id)
        if self.generation(lease.start_id) != lease.generation:
            raise CheckpointStop("fenced_out", f"generation {lease.generation} != {self.generation(lease.start_id)}")
        if claim is None or claim["generation"] != lease.generation or claim["owner"] != lease.owner:
            raise CheckpointStop("fenced_out", f"no active claim for {lease}")

    def guarded_append(self, lease: Lease, path: str | Path, line: bytes) -> None:
        """A durable write for a start, admitted only under its current lease (checked under the lock)."""
        with self._lock():
            self.check(lease)
            with open(path, "ab") as fh:
                fh.write(line.rstrip(b"\n") + b"\n")
                fh.flush()
                os.fsync(fh.fileno())

    def release(self, lease: Lease, *, reconciled: Mapping[str, Any], route_switch: bool = False,
                terminal: bool = False) -> dict[str, Any]:
        missing = [k for k in RECONCILE_KEYS if reconciled.get(k) is not True]
        with self._lock():
            self.check(lease)
            if missing:
                raise CheckpointStop("unreconciled_release", f"missing {missing}")
            rec = {"event": "released", "start_id": lease.start_id, "route": lease.route, "lane": lease.lane,
                   "owner": lease.owner, "generation": lease.generation, "reconciled": dict(reconciled),
                   "route_switch_allowed": bool(route_switch), "terminal": bool(terminal)}
            self._log(lease.start_id, rec)
            os.unlink(self._claim_path(lease.start_id))
            CK._fsync_dir(self._claim_path(lease.start_id).parent)
        return rec

    def record_fence_reconciliation(self, start_id: str, *, reconciled: Mapping[str, Any]) -> dict[str, Any]:
        """M3: log the reconciliation a fenced start needs before anyone may acquire it again."""
        missing = [k for k in FENCE_RECONCILE_KEYS if reconciled.get(k) is not True]
        with self._lock():
            if self.active_claim(start_id) is not None:
                raise CheckpointStop("duplicate_claim", f"{start_id} is held")
            ended = [h for h in self._history(start_id) if h["event"] in ("released", "fenced")]
            if not ended or ended[-1]["event"] != "fenced":
                raise CheckpointStop("not_fenced", f"{start_id}: the last owner was not fenced out")
            if missing:
                raise CheckpointStop("unreconciled_fence", f"missing {missing}")
            rec = {"event": "fence_reconciled", "start_id": start_id, "generation": ended[-1]["generation"],
                   "reconciled": dict(reconciled)}
            self._log(start_id, rec)
        return rec

    def fence_out(self, start_id: str, *, evidence: Mapping[str, Any]) -> dict[str, Any]:
        """The owner was lost (eviction, crash).  Needs evidence that it can no longer act; else STOP."""
        with self._lock():
            claim = self.active_claim(start_id)
            if claim is None:
                raise CheckpointStop("no_active_claim", start_id)
            if not any(evidence.get(k) is True for k in FENCE_EVIDENCE):
                raise CheckpointStop("cannot_fence_live_owner", f"evidence {dict(evidence)}")
            rec = {"event": "fenced", "start_id": start_id, "route": claim["route"], "lane": claim["lane"],
                   "owner": claim["owner"], "generation": claim["generation"], "evidence": dict(evidence),
                   "terminal": False}
            self._log(start_id, rec)
            os.unlink(self._claim_path(start_id))
            CK._fsync_dir(self._claim_path(start_id).parent)
        return rec


def on_scheduler_requeue(start_id: str, *, scheduler_job: str) -> None:
    """Science A100 ruling item 9: uncontrolled restart and requeue are disabled."""
    raise CheckpointStop("uncontrolled_requeue", f"{start_id}: scheduler requeue of {scheduler_job} refused")


def fenced_write_checkpoint(registry: OwnershipRegistry, lease: Lease, root: Path, **kwargs: Any) -> dict[str, Any]:
    """``write_checkpoint`` under the start's lease: a fenced-out (late) owner cannot publish."""
    with registry._lock():
        registry.check(lease)
        return CK.write_checkpoint(root, **kwargs)


# ----------------------------------------------------------------------------- eviction

def classify_eviction(*, at: str, checkpoint: Mapping[str, Any] | None,
                      observed: Mapping[str, Any]) -> dict[str, Any]:
    """Pause or STOP.  ``observed`` comes from the durable files after the eviction: ``ledger_records``,
    ``ledger_sha256``, ``pending_guards``, ``commit_events_after_boundary``, ``late_completion``,
    ``handback_verified``."""
    def stop(reason: str, detail: str = "") -> dict[str, Any]:
        return {"classification": "stop", "reason": reason, "detail": detail}

    if at not in ("between", "mid"):
        raise ValueError(at)
    if at == "mid":
        return stop("eviction_mid_decision", "in-flight work is ambiguous; never rolled back")
    if checkpoint is None:
        return stop("no_published_checkpoint")
    # M2: a failed or ambiguous query never proves absence; every field must be observed and well typed.
    missing = [k for k in EVICTION_OBSERVATION_KEYS if k not in observed or observed[k] is None]
    if missing:
        return stop("observation_incomplete", f"not observed {missing}")
    typed = {"ledger_records": isinstance(observed["ledger_records"], int)
             and not isinstance(observed["ledger_records"], bool),
             "ledger_sha256": isinstance(observed["ledger_sha256"], str),
             "pending_guards": isinstance(observed["pending_guards"], (list, tuple)),
             "commit_events_after_boundary": isinstance(observed["commit_events_after_boundary"], int)
             and not isinstance(observed["commit_events_after_boundary"], bool),
             "late_completion": isinstance(observed["late_completion"], bool),
             "handback_verified": isinstance(observed["handback_verified"], bool)}
    if not all(typed.values()):
        return stop("observation_incomplete", f"ill-typed {[k for k, ok in typed.items() if not ok]}")
    boundary = checkpoint["boundary"]
    want_ledger = checkpoint["files"].get("ledger", {}).get("sha256")
    if observed["ledger_records"] != int(boundary["ledger_records"]) or observed["ledger_sha256"] != want_ledger:
        return stop("subsequent_effects", f"ledger {observed['ledger_records']} records vs checkpoint "
                                          f"{boundary['ledger_records']}")
    if observed["commit_events_after_boundary"] != 0:
        return stop("subsequent_effects", "commit events after the checkpoint boundary")
    if observed["pending_guards"]:
        return stop("pending_guard", str(observed["pending_guards"]))
    if observed["late_completion"]:
        return stop("late_completion")
    if observed["handback_verified"] is not True:
        return stop("handback_unverified")
    return {"classification": "pause", "reason": "clean_boundary", "checkpoint_sha256": checkpoint["checkpoint_sha256"]}


# ----------------------------------------------------------------------------- aggregate admission

class AggregateAdmission:
    """Global worst-case reservation across lanes and routes (one cap, e.g. GPU-seconds)."""

    def __init__(self, path: str | Path, *, cap_s: float, authority_host: str, this_host: str | None = None):
        self.path = Path(path)
        self.cap_s = float(cap_s)
        if not math.isfinite(self.cap_s) or self.cap_s < 0.0:
            raise CheckpointStop("invalid_cap", str(cap_s))
        self.authority_host = authority_host
        self._this_host = this_host
        self._authority = self.path.with_name(self.path.name + ".AUTHORITY")
        _bind_authority(self._authority, authority_host=authority_host, this_host=this_host)
        with self._lock():
            if not self.path.is_file():
                CK.atomic_replace(self.path, CK.canonical({"schema": ADMISSION_SCHEMA, "cap_s": self.cap_s,
                                                           "reservations": {}, "charged": {},
                                                           "charged_total_s": 0.0}))
            elif float(_read_json(self.path)["cap_s"]) != self.cap_s:
                raise CheckpointStop("cap_mismatch", f"{self.path} holds another cap")

    def _lock(self):
        _bind_authority(self._authority, authority_host=self.authority_host, this_host=self._this_host)  # M5
        return _locked(self.path.with_name(self.path.name + ".lock"))

    def _state(self) -> dict[str, Any]:
        return _read_json(self.path)

    def _save(self, state: Mapping[str, Any]) -> None:
        CK.atomic_replace(self.path, CK.canonical(dict(state)))

    def snapshot(self) -> dict[str, Any]:
        with self._lock():
            s = self._state()
        reserved = sum(r["total_s"] for r in s["reservations"].values())
        return {**s, "reserved_total_s": reserved, "headroom_s": self.cap_s - s["charged_total_s"] - reserved}

    def reserve(self, start_id: str, *, lane: str, route: str, generation: int,
                components: Mapping[str, float]) -> dict[str, Any]:
        missing = [c for c in LIABILITY_COMPONENTS if c not in components]
        if missing:
            raise CheckpointStop("incomplete_liability", f"missing {missing}")
        values = {c: float(components[c]) for c in LIABILITY_COMPONENTS}
        if any(not (v >= 0.0) or v == float("inf") for v in values.values()):
            raise CheckpointStop("invalid_liability", str(values))
        total = sum(values.values())
        with self._lock():
            s = self._state()
            if start_id in s["reservations"]:
                raise CheckpointStop("double_reservation", f"{start_id} already reserved on "
                                                           f"{s['reservations'][start_id]['lane']}")
            if start_id in s["charged"]:
                raise CheckpointStop("already_settled", start_id)
            reserved = sum(r["total_s"] for r in s["reservations"].values())
            if s["charged_total_s"] + reserved + total > self.cap_s + 1e-9:
                raise CheckpointStop("insufficient_headroom",
                                     f"charged {s['charged_total_s']} + reserved {reserved} + {total} > {self.cap_s}")
            rec = {"lane": lane, "route": route, "generation": int(generation), "components": values,
                   "total_s": total}
            s["reservations"][start_id] = rec
            self._save(s)
        return rec

    def transfer(self, start_id: str, *, lane: str, route: str, generation: int) -> dict[str, Any]:
        """Route switch / resume on another lane: the single reservation moves; none is added."""
        with self._lock():
            s = self._state()
            rec = s["reservations"].get(start_id)
            if rec is None:
                raise CheckpointStop("no_reservation", start_id)
            if int(generation) <= int(rec["generation"]):
                raise CheckpointStop("fenced_out", f"generation {generation} <= {rec['generation']}")
            rec.setdefault("transfers", []).append({"from_generation": int(rec["generation"]),
                                                    "to_generation": int(generation)})
            rec.update(lane=lane, route=route, generation=int(generation))
            self._save(s)
        return rec

    def settle(self, start_id: str, *, generation: int, actual_s: float) -> dict[str, Any]:
        """Convert the reservation to the actual charge, once.  A repeat with the same values is a no-op."""
        actual = float(actual_s)
        if not (actual >= 0.0) or actual == float("inf"):
            raise CheckpointStop("invalid_charge", str(actual_s))
        with self._lock():
            s = self._state()
            done = s["charged"].get(start_id)
            if done is not None:
                if done["generation"] == int(generation) and done["actual_s"] == actual:
                    return {**done, "repeat": True}
                raise CheckpointStop("conflicting_settlement", f"{start_id}: {done} vs {generation}/{actual}")
            rec = s["reservations"].get(start_id)
            if rec is None:
                raise CheckpointStop("no_reservation", start_id)
            if int(generation) != int(rec["generation"]):
                raise CheckpointStop("fenced_out", f"settle generation {generation} != {rec['generation']}")
            out = {"generation": int(generation), "actual_s": actual, "reserved_s": rec["total_s"],
                   "overrun": actual > rec["total_s"] + 1e-9}
            s["charged"][start_id] = out
            s["charged_total_s"] = float(s["charged_total_s"]) + actual
            del s["reservations"][start_id]
            self._save(s)
        return out

    def record_execution(self, start_id: str, *, generation: int, kind: str) -> dict[str, Any]:
        """Durably note that the start began executing (dispatch, worker run, send) under ``generation``."""
        with self._lock():
            s = self._state()
            rec = s["reservations"].get(start_id)
            if rec is None:
                raise CheckpointStop("no_reservation", start_id)
            if int(generation) != int(rec["generation"]):
                raise CheckpointStop("fenced_out", f"execution generation {generation} != {rec['generation']}")
            rec.setdefault("executions", []).append({"generation": int(generation), "kind": str(kind)})
            self._save(s)
        return rec

    def cancel(self, start_id: str, *, generation: int, reason: str) -> dict[str, Any]:
        """A reserved start that never ran (not_run): the reservation is released with no charge.

        M4: only the current generation may cancel, and never a start with any recorded execution or transfer
        (a transfer means an earlier owner ran it); such a start is settled, not cancelled.
        """
        with self._lock():
            s = self._state()
            rec = s["reservations"].get(start_id)
            if rec is None:
                raise CheckpointStop("no_reservation", start_id)
            if int(generation) != int(rec["generation"]):
                raise CheckpointStop("fenced_out", f"cancel generation {generation} != {rec['generation']}")
            if rec.get("executions") or rec.get("transfers"):
                raise CheckpointStop("executed_start_not_cancellable",
                                     f"{start_id}: executions {rec.get('executions') or []}, "
                                     f"transfers {rec.get('transfers') or []}; settle it instead")
            del s["reservations"][start_id]
            self._save(s)
        return {**rec, "cancelled": reason}


def lease_dict(lease: Lease) -> dict[str, Any]:
    return asdict(lease)
