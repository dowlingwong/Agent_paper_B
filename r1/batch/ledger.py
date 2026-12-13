"""Durable stage ledger with one fenced writer.

The ledger is a directory that may live on a shared filesystem:

    ledger.jsonl          append-only event log (fsync per event)
    state.json            atomically replaced materialised snapshot
    writer.lock           fenced writer identity (O_EXCL)
    heartbeat.json        monitor liveness
    FREEZE.json           present means: no new submissions
    units/<key>/          per-unit intent, submission, attempts, receipt

The event log is the source of truth.  ``state.json`` is a cache that is
rewritten after every event; a reader replays the tail when the cache is
missing or behind.  A process may only append while it holds ``writer.lock``.
"""
from __future__ import annotations

import fcntl
import json
import os
import socket
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterator

from .util import (
    append_jsonl,
    atomic_write_json,
    iso,
    parse_iso,
    read_json,
    read_jsonl,
    sha256_bytes,
    utcnow,
)

SCHEMA = "r1.batch.ledger/v1"
TERMINAL_STATES = frozenset({"done", "failed", "verified", "stopped"})
ACTIVE_STATES = frozenset({"reserved", "submitted", "running", "unknown", "retry_pending"})


class LedgerError(RuntimeError):
    pass


class WriterBusy(LedgerError):
    pass


class Fenced(LedgerError):
    pass


class LedgerCorrupt(LedgerError):
    pass


@dataclass(frozen=True)
class WriterToken:
    owner: str
    host: str
    token: str
    epoch: int


def unit_key(stage_digest: str, root_id: str, arm: str = "default", repeat: int = 0, seed: int | None = None) -> str:
    """Stable key for one scheduling unit (never derived from an attempt)."""
    payload = {
        "stage": stage_digest,
        "root": root_id,
        "arm": arm,
        "repeat": int(repeat),
        "seed": None if seed is None else int(seed),
    }
    return sha256_bytes(json.dumps(payload, sort_keys=True).encode())[:32]


class Ledger:
    def __init__(
        self,
        root: str | Path,
        *,
        clock: Callable[[], Any] = utcnow,
        stale_after_s: float = 120.0,
        hostname: str | None = None,
    ) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "units").mkdir(exist_ok=True)
        self.clock = clock
        self.stale_after_s = float(stale_after_s)
        self.hostname = hostname or socket.gethostname()
        self._token: WriterToken | None = None
        self._state: dict | None = None

    # ---------------------------------------------------------------- paths
    @property
    def events_path(self) -> Path:
        return self.root / "ledger.jsonl"

    @property
    def state_path(self) -> Path:
        return self.root / "state.json"

    @property
    def lock_path(self) -> Path:
        return self.root / "writer.lock"

    @property
    def freeze_path(self) -> Path:
        return self.root / "FREEZE.json"

    def unit_dir(self, key: str) -> Path:
        return self.root / "units" / key

    # --------------------------------------------------------------- writer
    def _now(self):
        return self.clock()

    @contextmanager
    def _guard(self) -> Iterator[None]:
        """Serialise takeover, heartbeat and append on one advisory lock.

        ``writer.lock`` carries the fencing token, but the check-then-act around
        that token is not atomic by itself.  Every critical section takes this
        exclusive ``flock`` (released automatically when the process dies), so
        two processes cannot both move a stale lock aside, and an append cannot
        pass its fence check just before a takeover.  The guard is held only for
        the short critical section, never while a unit runs.
        """
        fd = os.open(self.root / "writer.guard", os.O_CREAT | os.O_RDWR, 0o644)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            yield
        finally:
            try:
                fcntl.flock(fd, fcntl.LOCK_UN)
            finally:
                os.close(fd)

    def acquire(self, owner: str, host: str | None = None) -> WriterToken:
        host = host or self.hostname
        if self._token is not None:
            self._assert_writer()
            self.heartbeat()
            return self._token
        with self._guard():
            cur = read_json(self.lock_path, None)
            if cur is not None:
                age = (self._now() - parse_iso(cur["heartbeat_utc"])).total_seconds()
                if age <= self.stale_after_s:
                    raise WriterBusy(
                        f"ledger writer held by {cur.get('owner')}@{cur.get('host')} "
                        f"(epoch {cur.get('epoch')}, heartbeat age {age:.1f}s)"
                    )
                stale = self.root / f"writer.stale.{cur.get('token', 'unknown')}"
                os.replace(self.lock_path, stale)
            epoch = int(cur.get("epoch", 1)) + 1 if cur else 1
            token = WriterToken(owner=owner, host=host, token=uuid.uuid4().hex, epoch=epoch)
            payload = {
                "schema": "r1.batch.writer/v1",
                "owner": token.owner,
                "host": token.host,
                "token": token.token,
                "epoch": token.epoch,
                "heartbeat_utc": iso(self._now()),
            }
            try:
                fd = os.open(self.lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o644)
            except FileExistsError as exc:
                raise WriterBusy("writer lock raced; another process acquired it") from exc
            try:
                with os.fdopen(fd, "w") as fh:
                    json.dump(payload, fh, sort_keys=True)
                    fh.write("\n")
                    fh.flush()
                    os.fsync(fh.fileno())
            except BaseException:
                self.lock_path.unlink(missing_ok=True)
                raise
        self._token = token
        self._state = self._load_state()
        self.append("writer_acquired", owner=owner, host=host, epoch=token.epoch)
        if cur is not None:
            self.append(
                "writer_takeover",
                previous_token=cur.get("token"),
                previous_owner=cur.get("owner"),
                previous_host=cur.get("host"),
                epoch=token.epoch,
            )
        return token

    def _assert_writer(self) -> None:
        if self._token is None:
            raise Fenced("ledger writer token is not held by this process")
        cur = read_json(self.lock_path, None)
        if cur is None or cur.get("token") != self._token.token:
            raise Fenced("ledger writer fence moved to another process")

    def assert_writer(self) -> None:
        """Public fence check for use immediately before a submit side effect."""
        self._assert_writer()

    @property
    def epoch(self) -> int:
        if self._token is None:
            raise Fenced("ledger writer token is not held by this process")
        return self._token.epoch

    def heartbeat(self, *, note: str | None = None) -> None:
        with self._guard():
            self._assert_writer()
            cur = read_json(self.lock_path, None) or {}
            cur["heartbeat_utc"] = iso(self._now())
            if note:
                cur["note"] = note
            atomic_write_json(self.lock_path, cur)
            atomic_write_json(
                self.root / "heartbeat.json",
                {
                    "schema": "r1.batch.heartbeat/v1",
                    "owner": self._token.owner if self._token else None,
                    "token": self._token.token if self._token else None,
                    "utc": iso(self._now()),
                    "note": note,
                },
            )

    def release(self) -> None:
        if self._token is None:
            return
        with self._guard():
            cur = read_json(self.lock_path, None)
            if cur is not None and cur.get("token") == self._token.token:
                self.lock_path.unlink(missing_ok=True)
        self._token = None

    # ----------------------------------------------------------------- state
    def _empty_state(self) -> dict:
        return {
            "schema": SCHEMA,
            "seq": 0,
            "stage_id": None,
            "stage_digest": None,
            "stage_body_digest": None,
            "frozen": None,
            "units": {},
            "counters": {"submitted": 0, "verified": 0, "failed": 0, "retried": 0, "orphans": 0},
            "charges": {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
            "unverified_charges": {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0},
            "infra_roots": [],
            "first_attempt_outcomes": {},
            "batch_closes": {},
            "last_event": None,
        }

    def _load_state(self) -> dict:
        snap = read_json(self.state_path, None)
        try:
            events = read_jsonl(self.events_path)
        except ValueError as exc:
            raise LedgerCorrupt(str(exc)) from exc
        if snap is None:
            state = self._empty_state()
            for event in events:
                self._apply(state, event)
            return state
        if not isinstance(snap, dict) or snap.get("schema") != SCHEMA:
            raise LedgerCorrupt(f"{self.state_path} is not a {SCHEMA} snapshot")
        seq = int(snap.get("seq", 0))
        if seq > len(events):
            raise LedgerCorrupt(
                f"snapshot seq {seq} is ahead of the event log ({len(events)} events); refusing to guess"
            )
        state = snap
        for event in events[seq:]:
            self._apply(state, event)
        return state

    def state(self) -> dict:
        if self._state is None:
            self._state = self._load_state()
        return self._state

    def append(self, kind: str, **fields: Any) -> dict:
        with self._guard():
            self._assert_writer()
            state = self.state()
            seq = int(state["seq"]) + 1
            event = {"seq": seq, "utc": iso(self._now()), "kind": kind, "writer": self._token.token if self._token else None, **fields}
            append_jsonl(self.events_path, event)
            self._apply(state, event)
            atomic_write_json(self.state_path, state)
            return event

    @staticmethod
    def _apply(state: dict, event: dict) -> None:
        kind = event["kind"]
        state["seq"] = int(event["seq"])
        state["last_event"] = event
        if kind == "stage_init":
            state["stage_id"] = event.get("stage_id")
            state["stage_digest"] = event.get("stage_digest")
            state["stage_body_digest"] = event.get("stage_body_digest")
        elif kind == "reserve":
            key = event["unit"]
            unit = state["units"].setdefault(
                key,
                {
                    "key": key,
                    "root_id": event.get("root_id"),
                    "attempt": 0,
                    "attempts": [],
                    "state": "pending",
                },
            )
            if int(event.get("attempt", 0)) != int(unit.get("attempt", 0)):
                # A new attempt must prove absence afresh; checks belong to an
                # attempt, not to the unit's whole life.  The same holds for a
                # partial host charge sample: it bounds only the attempt that
                # was alive when it was taken.
                unit["absence_checks"] = []
                unit["charge_sample"] = None
                unit["charge_sample_utc"] = None
            unit["state"] = "reserved"
            unit["attempt"] = int(event.get("attempt", unit["attempt"] + 1))
            unit["intent_utc"] = event["utc"]
            unit["command"] = event.get("command")
            unit["spec_digest"] = event.get("spec_digest")
            # Admission clears any bounded transient-refusal streak for this
            # root, including one recorded by an earlier monitor process.
            state.setdefault("transient_blocks", {}).pop(event.get("root_id"), None)
            unit["reserved_charge"] = {
                "gpu_hours": float(event.get("gpu_hours", 0.0)),
                "cpu_hours": float(event.get("cpu_hours", 0.0)),
                "money_cny": float(event.get("money_cny", 0.0)),
                "reserved_bytes": int(event.get("reserved_bytes", 0)),
                "peak_bytes": int(event.get("peak_bytes", 0)),
            }
            # Keep the card assignment with the attempt so admission can
            # enforce one lane per GPU (and the launch can pin the device).
            unit["gpu_uuid"] = event.get("gpu_uuid")
            unit.setdefault("attempts", []).append(
                {"attempt": unit["attempt"], "utc": event["utc"], "result": "reserved"}
            )
        elif kind == "submitted":
            unit = state["units"][event["unit"]]
            unit["state"] = "submitted"
            unit["remote_name"] = event["remote_name"]
            unit["job_id"] = event.get("job_id")
            unit["submitted_utc"] = event["utc"]
            state["counters"]["submitted"] += 1
        elif kind == "poll":
            unit = state["units"].get(event["unit"])
            if unit is not None and unit["state"] not in TERMINAL_STATES:
                unit["last_poll_utc"] = event["utc"]
                unit["last_remote_state"] = event.get("state")
                if event.get("state") == "running":
                    unit["state"] = "running"
                    unit["started_utc"] = event.get("started_utc") or unit.get("started_utc")
        elif kind == "unknown":
            unit = state["units"][event["unit"]]
            unit["state"] = "unknown"
            unit["unknown_utc"] = event["utc"]
        elif kind == "proved_absent":
            unit = state["units"][event["unit"]]
            unit.setdefault("absence_checks", []).append(event["utc"])
        elif kind == "terminal":
            unit = state["units"][event["unit"]]
            unit["state"] = "done" if event.get("exit") == 0 else "failed"
            unit["exit"] = event.get("exit")
            unit["ended_utc"] = event["utc"]
            unit["terminal_utc"] = event["utc"]
            unit["terminal_evidence"] = event.get("evidence")
            # Keep each attempt's terminal evidence so a later reconciliation
            # can tell an expected terminal earlier attempt from a duplicate
            # that materialised after the retry (B4).
            unit.setdefault("attempt_terminal", {})[str(unit.get("attempt", 0))] = event.get("evidence") or {}
            unit.setdefault("attempts", []).append(
                {"attempt": unit.get("attempt", 0), "utc": event["utc"], "result": unit["state"], "exit": event.get("exit")}
            )
            if unit["state"] == "failed":
                state["counters"]["failed"] += 1
            evidence = event.get("evidence") or {}
            if evidence.get("infrastructure_reason") is not None:
                infra = state.setdefault("infra_roots", [])
                root_id = unit.get("root_id")
                if root_id and root_id not in infra:
                    infra.append(root_id)
            # B1: the first attempt's outcome is durable and roster-ordered.
            # Completion order is irrelevant to the retry streak.
            if int(unit.get("attempt", 0)) == 1 and unit.get("root_id"):
                outcomes = state.setdefault("first_attempt_outcomes", {})
                root_id = unit["root_id"]
                if root_id not in outcomes:
                    if event.get("exit") == 0:
                        outcome = "ok"
                    elif evidence.get("infrastructure_reason") is not None or event.get("exit") is None:
                        outcome = "infra"
                    else:
                        outcome = "scientific"
                    outcomes[root_id] = outcome
        elif kind == "receipt":
            unit = state["units"][event["unit"]]
            unit["receipt_ok"] = bool(event.get("ok"))
            unit["receipt_problems"] = event.get("problems", [])
            unit["receipt_record"] = {
                "ok": bool(event.get("ok")),
                "problems": list(event.get("problems", [])),
                "receipt": event.get("receipt"),
            }
            if unit.get("receipt_ok") and unit.get("state") == "done":
                unit["state"] = "verified"
                state["counters"]["verified"] += 1
            elif not unit.get("receipt_ok"):
                unit["state"] = "stopped"
        elif kind == "receipt_conflict":
            # M1: a differing second receipt halts the stage instead of
            # overwriting the first one or silently stopping the unit.
            unit = state["units"].get(event["unit"])
            if unit is not None:
                unit["state"] = "stopped"
                unit["receipt_conflict"] = {
                    "utc": event["utc"],
                    "ok": event.get("ok"),
                    "problems": event.get("problems", []),
                }
            state["frozen"] = {
                "utc": event["utc"],
                "reason": "conflicting receipt for " + str(event.get("unit")),
                "unit": event.get("unit"),
                "by": "ledger",
            }
        elif kind == "attempt_receipt":
            unit = state["units"].get(event["unit"])
            if unit is not None:
                unit.setdefault("attempt_receipts", []).append(
                    {"attempt": unit.get("attempt"), **event.get("receipt", {})}
                )
        elif kind == "scientific":
            # M3: a scientific failure is a retained terminal result, not a
            # stage freeze and not a retry.
            unit = state["units"].get(event["unit"])
            if unit is not None:
                unit["state"] = "failed"
                unit["scientific"] = True
                unit["scientific_receipt"] = event.get("receipt")
        elif kind == "charge_sample":
            unit = state["units"].get(event["unit"])
            if unit is not None:
                unit["charge_sample"] = event.get("charge")
                unit["charge_sample_utc"] = event["utc"]
        elif kind == "charge":
            unit = state["units"][event["unit"]]
            unit["charge"] = event.get("charge")
            unit["charge_ok"] = event.get("ok")
            unit["charge_detail"] = event.get("detail")
            charge = event.get("charge") or {}
            bucket = "charges" if event.get("ok") is True else "unverified_charges"
            state.setdefault(bucket, {"gpu_hours": 0.0, "cpu_hours": 0.0, "money_cny": 0.0})
            state[bucket]["gpu_hours"] += float(charge.get("gpu_hours", 0.0))
            state[bucket]["cpu_hours"] += float(charge.get("cpu_hours", 0.0))
            state[bucket]["money_cny"] += float(charge.get("money_cny", 0.0))
        elif kind == "infra_streak":
            state["infra_roots"] = [str(r) for r in event.get("streak", [])][-2:]
        elif kind == "retry":
            unit = state["units"][event["unit"]]
            unit["state"] = "retry_pending"
            unit["last_retry_utc"] = event["utc"]
            unit["last_retry_reason"] = event.get("reason")
            state["counters"]["retried"] += 1
        elif kind == "orphan":
            unit = state["units"].get(event["unit"])
            if unit is not None:
                unit["state"] = "stopped"
                unit["orphan"] = {"utc": event["utc"], "remote_name": event.get("remote_name"), "detail": event.get("detail")}
            state["counters"]["orphans"] += 1
        elif kind == "freeze":
            state["frozen"] = {
                "utc": event["utc"],
                "reason": event.get("reason"),
                "unit": event.get("unit"),
                "by": event.get("by"),
                "detail": event.get("detail"),
            }
        elif kind == "unfreeze":
            state["frozen"] = None
        elif kind == "duplicate_attempt":
            unit = state["units"].get(event["unit"])
            if unit is not None:
                unit.setdefault("duplicates", []).append(event["utc"])
        elif kind == "stage_body_bind":
            state["stage_body_digest"] = event.get("stage_body_digest")
        elif kind == "batch_close":
            close = event.get("close") or {}
            state.setdefault("batch_closes", {})[str(close.get("batch"))] = close
        elif kind in {"blocked_disk", "blocked_cap"}:
            detail = event.get("detail") or {}
            reservation = detail.get("reservation") or {}
            root_id = detail.get("root_id") or reservation.get("root_id")
            if root_id is not None:
                blocks = state.setdefault("transient_blocks", {})
                if detail.get("transient"):
                    blocks[root_id] = int(blocks.get(root_id, 0)) + 1
                else:
                    blocks.pop(root_id, None)
        elif kind == "transient_blocks_cleared":
            blocks = state.setdefault("transient_blocks", {})
            for root_id in event.get("root_ids") or []:
                blocks.pop(root_id, None)
        elif kind in {"stage_init", "writer_acquired", "writer_takeover"}:
            pass
        else:
            raise LedgerCorrupt(f"unknown ledger event kind {kind!r} at seq {event.get('seq')}")

    # ----------------------------------------------------------- unit writes
    def begin_attempt(
        self,
        key: str,
        root_id: str,
        command: list[str],
        spec: dict | None = None,
        *,
        gpu_hours: float = 0.0,
        cpu_hours: float = 0.0,
        money_cny: float = 0.0,
        reserved_bytes: int = 0,
        peak_bytes: int = 0,
        gpu_uuid: str | None = None,
        **fields: Any,
    ) -> dict:
        """Reserve one attempt for a unit. Idempotent only while an attempt is live."""
        state = self.state()
        unit = state["units"].get(key)
        if unit is not None and unit["state"] in {"reserved", "submitted", "running", "unknown"}:
            return unit
        command = [str(part) for part in command]
        digest = sha256_bytes(json.dumps({"command": command, "spec": spec or {}}, sort_keys=True).encode())
        attempt = int(unit.get("attempt", 0)) + 1 if unit else 1
        event = self.append(
            "reserve",
            unit=key,
            root_id=root_id,
            attempt=attempt,
            command=command,
            spec_digest=digest,
            gpu_hours=float(gpu_hours),
            cpu_hours=float(cpu_hours),
            money_cny=float(money_cny),
            reserved_bytes=int(reserved_bytes),
            peak_bytes=int(peak_bytes),
            gpu_uuid=gpu_uuid,
            **fields,
        )
        atomic_write_json(
            self.unit_dir(key) / f"intent-{attempt}.json",
            {
                "schema": "r1.batch.intent/v1",
                "unit": key,
                "root_id": root_id,
                "attempt": attempt,
                "command": command,
                "spec_digest": digest,
                "reserved_charge": {
                    "gpu_hours": float(gpu_hours),
                    "cpu_hours": float(cpu_hours),
                    "money_cny": float(money_cny),
                    "reserved_bytes": int(reserved_bytes),
                    "peak_bytes": int(peak_bytes),
                },
                "gpu_uuid": gpu_uuid,
                "utc": event["utc"],
                "stage_id": state.get("stage_id"),
                "stage_digest": state.get("stage_digest"),
            },
        )
        return self.state()["units"][key]

    def record_submitted(self, key: str, remote_name: str, job_id: str | None = None, **fields: Any) -> None:
        self.append("submitted", unit=key, remote_name=remote_name, job_id=job_id, **fields)
        unit = self.state()["units"][key]
        atomic_write_json(
            self.unit_dir(key) / f"submitted-{unit['attempt']}.json",
            {
                "schema": "r1.batch.submission/v1",
                "unit": key,
                "attempt": unit["attempt"],
                "remote_name": remote_name,
                "job_id": job_id,
                "utc": unit["submitted_utc"],
            },
        )

    def record_poll(self, key: str, state_name: str, **fields: Any) -> None:
        self.append("poll", unit=key, state=state_name, **fields)

    def record_unknown(self, key: str, detail: str | None = None) -> None:
        self.append("unknown", unit=key, detail=detail)

    def record_proved_absent(self, key: str, checks: int) -> None:
        self.append("proved_absent", unit=key, checks=checks)

    def record_terminal(self, key: str, exit_code: int | None, evidence: dict | None = None) -> None:
        self.append("terminal", unit=key, exit=exit_code, evidence=evidence or {})

    def record_receipt(self, key: str, ok: bool, problems: list[str], receipt: dict | None = None) -> None:
        unit = self.state()["units"].get(key)
        if unit is not None and "receipt_ok" in unit:
            previous = unit.get("receipt_record") or {}
            core_previous = {k: v for k, v in (previous.get("receipt") or {}).items() if k != "verified_utc"}
            core_new = {k: v for k, v in (receipt or {}).items() if k != "verified_utc"}
            if previous.get("ok") == ok and previous.get("problems") == problems and core_previous == core_new:
                return  # an identical replay changes nothing
            self.append(
                "receipt_conflict",
                unit=key,
                ok=ok,
                problems=list(problems),
                previous=previous,
            )
            return
        self.append("receipt", unit=key, ok=ok, problems=problems, receipt=receipt)
        if receipt is not None:
            atomic_write_json(self.unit_dir(key) / "receipt.json", receipt)

    def record_attempt_receipt(self, key: str, receipt: dict) -> None:
        """M3: one reconciliation receipt per attempt, including failed ones."""
        self.append("attempt_receipt", unit=key, receipt=receipt)

    def record_scientific(self, key: str, receipt: dict) -> None:
        """M3: retain a scientific failure without retrying or freezing."""
        self.append("scientific", unit=key, receipt=receipt)

    def record_charge_sample(self, key: str, charge: dict) -> None:
        """One independent sample taken while the child was still alive.

        The attempt is stamped here so a retry can never inherit the previous
        attempt's partial counter.
        """
        unit = self.state()["units"].get(key)
        attempt = int(unit.get("attempt", 0)) if unit else 0
        self.append("charge_sample", unit=key, charge={**dict(charge), "attempt": attempt})

    def record_charge(self, key: str, charge: dict, ok: bool | None, detail: str | None = None) -> None:
        self.append("charge", unit=key, charge=charge, ok=ok, detail=detail)

    def record_retry(self, key: str, reason: str, detail: dict | None = None) -> None:
        self.append("retry", unit=key, reason=reason, detail=detail or {})

    def record_infra_streak(self, streak: list[str], root_id: str | None = None, infrastructure: bool | None = None) -> None:
        self.append("infra_streak", streak=list(streak)[-2:], root_id=root_id, infrastructure=infrastructure)

    def record_duplicate_attempt(self, key: str, remote_name: str) -> None:
        self.append("duplicate_attempt", unit=key, remote_name=remote_name)

    def record_orphan(self, key: str, remote_name: str, detail: dict | None = None) -> None:
        self.append("orphan", unit=key, remote_name=remote_name, detail=detail or {})

    def record_blocked(self, kind: str, unit: str, detail: dict | None = None) -> None:
        self.append(kind, unit=unit, detail=detail or {})

    def clear_transient_blocks(self, root_ids: list[str]) -> None:
        """End a bounded transient-refusal streak for roots no longer refused."""
        roots = sorted({str(root_id) for root_id in root_ids if root_id})
        if roots:
            self.append("transient_blocks_cleared", root_ids=roots)

    def record_batch_close(self, close: dict) -> None:
        """Seal one hash-linked batch receipt; a replay changes nothing."""
        number = int(close.get("batch", 0))
        if number < 1:
            raise LedgerError("batch number must be positive")
        if number > 1 and str(number - 1) not in (self.state().get("batch_closes") or {}):
            raise LedgerError(f"batch {number} cannot close before batch {number - 1}")
        existing = (self.state().get("batch_closes") or {}).get(str(number))
        if existing is not None:
            if existing.get("close_sha256") != close.get("close_sha256"):
                raise LedgerError(f"conflicting batch close for batch {number}")
            return
        self.append("batch_close", close=close)

    # --------------------------------------------------------------- controls
    def freeze(self, reason: str, unit: str | None = None, by: str = "monitor", detail: dict | None = None) -> None:
        atom = {
            "schema": "r1.batch.freeze/v1",
            "utc": iso(self._now()),
            "reason": reason,
            "unit": unit,
            "by": by,
        }
        if detail is not None:
            atom["detail"] = detail
        atomic_write_json(self.freeze_path, atom)
        self.append("freeze", reason=reason, unit=unit, by=by, detail=detail)

    def clear_freeze(self, by: str, reason: str) -> None:
        cur = read_json(self.freeze_path, None)
        if cur is not None:
            atomic_write_json(
                self.root / "FREEZE.cleared.json",
                {"schema": "r1.batch.freeze-cleared/v1", "utc": iso(self._now()), "by": by, "reason": reason, "was": cur},
            )
        # The fenced append comes first: a process that has lost the writer
        # fence must not be able to unlink another writer's freeze (M2).
        self.append("unfreeze", by=by, reason=reason)
        if cur is not None:
            current = read_json(self.freeze_path, None)
            if current is not None and current.get("utc") == cur.get("utc"):
                self.freeze_path.unlink(missing_ok=True)

    def frozen(self) -> dict | None:
        return read_json(self.freeze_path, None) or self.state().get("frozen")

    def init_stage(self, stage_id: str, stage_digest: str, stage_body_digest: str | None = None) -> None:
        state = self.state()
        current_digest = state.get("stage_digest")
        if current_digest is None:
            self.append(
                "stage_init",
                stage_id=stage_id,
                stage_digest=stage_digest,
                stage_body_digest=stage_body_digest,
            )
            return
        current_id = state.get("stage_id")
        current_body = state.get("stage_body_digest")
        if current_digest != stage_digest or current_id != stage_id:
            raise LedgerError(
                f"ledger is bound to stage {current_id} ({current_digest}), not {stage_id} ({stage_digest})"
            )
        if stage_body_digest is not None and current_body is not None and current_body != stage_body_digest:
            raise LedgerError(
                f"ledger is bound to stage body {current_body}, not {stage_body_digest}; "
                "a changed roster or host is a different stage"
            )
        if current_body is None and stage_body_digest is not None:
            # A ledger written before the body binding existed is upgraded in
            # place, never silently rebound to another roster.
            self.append("stage_body_bind", stage_body_digest=stage_body_digest)

    def summary(self) -> dict:
        state = self.state()
        counts: dict[str, int] = {}
        for unit in state["units"].values():
            counts[unit["state"]] = counts.get(unit["state"], 0) + 1
        return {
            "stage_id": state.get("stage_id"),
            "stage_digest": state.get("stage_digest"),
            "stage_body_digest": state.get("stage_body_digest"),
            "frozen": self.frozen(),
            "units": counts,
            "counters": dict(state["counters"]),
            "charges": dict(state["charges"]),
            "unverified_charges": dict(state.get("unverified_charges", {})),
            "infra_roots": list(state.get("infra_roots", [])),
            "first_attempt_outcomes": dict(state.get("first_attempt_outcomes", {})),
            "batch_closes": dict(state.get("batch_closes", {})),
            "seq": state.get("seq"),
        }
