"""§4F single-card lane binder (compute/20261219-75 addenda 67, 71 B4 and 76 R1–R2). Inactive.

``choose`` is the published add. 67 rule (``reports/20261219-75-67/selection.py`` on coord/compute
e2ac237e7), unchanged. ``LaneBinder`` is the only caller and owns every lane-binding decision:

* the state directory is the lane run root (frozen in 8h r3); it holds the binding record, the
  append-only lane journal and the lock;
* every operation runs under an exclusive ``flock`` with a fresh random lock epoch;
* ``entry(probe)`` calls the pinned probe producer itself, under the lock, and stamps
  ``t0``/``t1`` with its own clock; ``observed_at = t0``; a call longer than
  ``MAX_PROBE_DURATION_S`` or older than ``MAX_PROBE_AGE_S`` is refused, and a producer whose
  script digest is not the frozen one is refused (add. 76 R2);
* the binding is anchored twice (add. 76 R1): the record is written once (exclusive create, file
  and directory fsynced), then its digest is appended to the hash-chained lane journal and
  fsynced, before ``entry`` returns a UUID, so before any acquisition. At every entry the
  journal must name exactly one binding whose digest and UUID equal the record's;
* ``first_k`` holds only when there is no record **and** the journal shows no binding, no
  acquisition and no campaign start for the lane; a lost, replaced or rewritten record is refused;
* ``choose`` is never called once a record exists; later entries only re-check the bound UUID;
* a record whose UUID or ordered set is not the frozen set is refused.

``entry`` returns the bound UUID when the card is idle now, or ``None`` (hold this entry; never
substitute). Every refusal is a ``ValueError``; the caller treats any exception as a hold.
Nothing here opens a transport or acquires a lease; the probe producer's ``execute`` is injected.

Not covered in code: a restart pointed at a different, empty run root starts a fresh lane. The
run root is fixed by the stage record (8h r3) and the runner's durable roots; that binding, not
this module, excludes it.
"""
from __future__ import annotations

import contextlib
import fcntl
import hashlib
import json
import math
import os
import re
import time
from pathlib import Path

SCHEMA = "b4f-lane-binding-v2"
JOURNAL_SCHEMA = "b4f-lane-journal-v1"
MAX_PROBE_AGE_S = 60.0       # candidate; frozen in 8h r3
MAX_PROBE_DURATION_S = 30.0  # candidate; frozen in 8h r3
RECORD_NAME = "lane_binding.json"
JOURNAL_NAME = "lane_journal.jsonl"
LOCK_NAME = "lane_binding.lock"
FIELDS = ("processes", "contexts", "excess_memory_bytes", "leases", "utilization")
START_EVENTS = frozenset({"acquisition", "campaign_start"})
NOTE_EVENTS = frozenset({"acquisition", "campaign_start", "release"})
_UUID = r'GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'
_HEX64 = re.compile(r"[0-9a-f]{64}")
# add. 82 R8: no "." in a lane id. A lease entry is "<uuid>.<lane id>"; a dotted lane id would make
# the registry suffix ambiguous (durable_starts compares the whole suffix as well).
_LANE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_:-]{0,127}")
_GENESIS_PREV = "0" * 64


def choose(ordered, evidence, bound, first_k):
    if not ordered or len(set(ordered)) != len(ordered) or len(ordered)>4:
        raise ValueError("invalid frozen set")
    if any(not re.fullmatch(r'GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}', u)
           for u in ordered):
        raise ValueError("physical UUID required")
    if bound is None and first_k is True:
        candidates = ordered
    elif bound in ordered and first_k is False:
        candidates = [bound]
    else:
        raise ValueError("lane binding conflict")
    for u in candidates:
        row = evidence[u]
        if row["uuid"] != u or row["mapping_verified"] is not True:
            raise ValueError("alias or changed hardware")
        values = [row[k] for k in ("processes", "contexts", "excess_memory_bytes",
                                   "leases", "utilization")]
        if any(type(x) is not int or x<0 for x in values):
            raise ValueError("incomplete probe")
        if not any(values):
            return u
    return None


def _refuse(why):
    raise ValueError(f"§4F lane binder: {why}")


def _canon(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def _unique(pairs):
    if len({k for k, _ in pairs}) != len(pairs):
        _refuse("duplicate key")
    return dict(pairs)


def _no_constant(name):
    _refuse(f"non-finite constant {name}")


def _strict(raw: bytes, what: str):
    try:
        return json.loads(raw, object_pairs_hook=_unique, parse_constant=_no_constant)
    except json.JSONDecodeError:
        _refuse(f"{what} unreadable")


def _frozen(ordered):
    if type(ordered) not in (list, tuple):
        _refuse("frozen set must be a list")
    ordered = tuple(ordered)
    if not ordered or len(ordered) > 4 or len(set(ordered)) != len(ordered):
        _refuse("invalid frozen set")
    if any(type(u) is not str or not re.fullmatch(_UUID, u) for u in ordered):
        _refuse("physical UUID required")
    return ordered


def _finite_float(x) -> bool:
    return type(x) is float and math.isfinite(x)


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class PinnedProbe:
    """The pinned all-user probe producer (add. 76 R2).

    ``script_path`` is read and its SHA-256 checked against ``sha256`` on **every** call, before
    ``execute(script_bytes) -> bytes`` runs it (for example through the scoped Ada transport);
    ``parse(output) -> rows`` turns the output into the per-UUID rows. The binder calls this
    object itself, under its lock, and never accepts rows or timestamps from its caller.
    """

    def __init__(self, script_path, sha256, execute, parse):
        if type(sha256) is not str or not _HEX64.fullmatch(sha256):
            _refuse("probe producer digest must be a SHA-256")
        if not callable(execute) or not callable(parse):
            _refuse("probe producer needs execute and parse")
        self.script_path = Path(script_path)
        self.producer_sha256 = sha256
        self._execute = execute
        self._parse = parse

    def __call__(self):
        data = self.script_path.read_bytes()
        if hashlib.sha256(data).hexdigest() != self.producer_sha256:
            _refuse("probe producer script digest differs from the pin")
        return self._parse(self._execute(data))


class LaneBinder:
    def __init__(self, run_root, ordered, *, lane_id, probe_sha256,
                 max_probe_age_s=MAX_PROBE_AGE_S, max_probe_duration_s=MAX_PROBE_DURATION_S,
                 clock=time.time, execute=None, parse=None, prior_starts=None):
        """``execute``/``parse`` (both or neither): the producer must carry exactly these objects
        (identity). ``prior_starts() -> list``: the runner's durable start evidence for this lane
        (attempt directories, lease registry entries); any entry refuses ``first_k`` (add. 80 C2).
        The production launcher (``b4f_lane_launch``) always passes all three."""
        if (execute is None) != (parse is None) or (execute is not None and not (
                callable(execute) and callable(parse))):
            _refuse("execute and parse must be bound together")
        if prior_starts is not None and not callable(prior_starts):
            _refuse("prior_starts must be callable")
        self._execute, self._parse, self._prior_starts = execute, parse, prior_starts
        self.ordered = _frozen(ordered)
        if type(lane_id) is not str or not _LANE.fullmatch(lane_id):
            _refuse("lane id")
        if type(probe_sha256) is not str or not _HEX64.fullmatch(probe_sha256):
            _refuse("probe producer digest must be a SHA-256")
        if (not _finite_float(max_probe_age_s) or not 0 < max_probe_age_s <= MAX_PROBE_AGE_S):
            _refuse("probe age limit outside the frozen maximum")
        if (not _finite_float(max_probe_duration_s)
                or not 0 < max_probe_duration_s <= MAX_PROBE_DURATION_S):
            _refuse("probe duration limit outside the frozen maximum")
        self.lane_id = lane_id
        self.probe_sha256 = probe_sha256
        self.max_age = max_probe_age_s
        self.max_duration = max_probe_duration_s
        self.dir = Path(run_root)
        self.record_path = self.dir / RECORD_NAME
        self.journal_path = self.dir / JOURNAL_NAME
        self.lock_path = self.dir / LOCK_NAME
        self.ordered_sha256 = hashlib.sha256(_canon(list(self.ordered))).hexdigest()
        self._clock = clock
        self._epoch = None

    # -- lock -------------------------------------------------------------------------------
    @contextlib.contextmanager
    def locked(self):
        """Exclusive, non-blocking, non-reentrant. Yields the fresh lock epoch."""
        if self._epoch is not None:
            _refuse("lock is not reentrant")
        if not self.dir.is_dir():
            _refuse("lane run root missing")
        fd = os.open(self.lock_path, os.O_RDWR | os.O_CREAT, 0o600)
        try:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                _refuse("lane lock held elsewhere")
            self._epoch = os.urandom(16).hex()
            try:
                yield self._epoch
            finally:
                self._epoch = None
                fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)

    def _now(self) -> float:
        t = self._clock()
        if not _finite_float(t):
            _refuse("clock returned a non-finite or non-float time")
        return t

    # -- probe (R2) -------------------------------------------------------------------------
    def _probe(self, producer):
        if self._epoch is None:
            _refuse("not under the lane lock")
        if type(producer) is not PinnedProbe:  # add. 80 N5: no subclass may override __call__
            _refuse("probe must be the pinned producer; caller-supplied rows are refused")
        if producer.producer_sha256 != self.probe_sha256:
            _refuse("probe producer is not the frozen one")
        if self._execute is not None and (producer._execute is not self._execute
                                          or producer._parse is not self._parse):
            _refuse("probe execute/parse are not the bound ones")  # add. 80 C1 (identity)
        epoch = self._epoch
        t0 = self._now()
        rows = producer()
        t1 = self._now()
        if self._epoch != epoch:
            _refuse("lock epoch changed during the probe")
        if not 0.0 <= t1 - t0 <= self.max_duration:
            _refuse(f"probe duration {t1 - t0!r} s outside [0, {self.max_duration}]")
        age = self._now() - t0
        if not 0.0 <= age <= self.max_age:
            _refuse(f"probe age {age!r} s outside [0, {self.max_age}]")
        if type(rows) is not dict or set(rows) != set(self.ordered):
            _refuse("probe must cover exactly the frozen set")
        for u, row in rows.items():
            if type(row) is not dict or set(row) != {"uuid", "mapping_verified", *FIELDS}:
                _refuse(f"malformed probe row {u}")
        receipt = dict(lock_epoch=epoch, observed_at=t0, finished_at=t1,
                       producer_sha256=producer.producer_sha256, rows=rows)
        return rows, t0, hashlib.sha256(_canon(receipt)).hexdigest()

    # -- journal (R1) -----------------------------------------------------------------------
    def _read_journal(self):
        try:
            raw = self.journal_path.read_bytes()
        except FileNotFoundError:
            return []
        if raw and not raw.endswith(b"\n"):
            _refuse("journal has a partial last line")
        prev = _GENESIS_PREV
        events = []
        for i, line in enumerate(raw.split(b"\n")[:-1] if raw else []):
            ev = _strict(line, "journal line")
            if (type(ev) is not dict or ev.get("schema") != JOURNAL_SCHEMA or ev.get("seq") != i
                    or ev.get("prev") != prev or ev.get("lane_id") != self.lane_id
                    or type(ev.get("event")) is not str):
                _refuse(f"journal line {i} breaks the chain")
            if line != _canon(ev):
                _refuse(f"journal line {i} is not canonical")
            prev = hashlib.sha256(line).hexdigest()
            events.append(ev)
        if events:
            g = events[0]
            if (g["event"] != "open" or g.get("ordered_sha256") != self.ordered_sha256
                    or g.get("probe_sha256") != self.probe_sha256
                    or g.get("run_root") != str(self.dir.resolve())):
                _refuse("journal opened for another lane, set, producer or run root")
            if any(ev["event"] == "open" for ev in events[1:]):
                _refuse("journal reopened")
        return events

    def _append(self, events, event, **fields):
        if self._epoch is None:
            _refuse("not under the lane lock")
        prev = (hashlib.sha256(_canon(events[-1])).hexdigest() if events else _GENESIS_PREV)
        ev = dict(fields, schema=JOURNAL_SCHEMA, seq=len(events), prev=prev,
                  lane_id=self.lane_id, event=event, lock_epoch=self._epoch, at=self._now())
        line = _canon(ev) + b"\n"
        created = not self.journal_path.exists()
        fd = os.open(self.journal_path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            if os.write(fd, line) != len(line):
                _refuse("short journal write")
            os.fsync(fd)
        finally:
            os.close(fd)
        if created:
            _fsync_dir(self.dir)
        after = self._read_journal()
        if len(after) != len(events) + 1 or after[-1] != ev:
            _refuse("journal read-back differs")
        return after

    def _open_journal(self, events):
        if events:
            return events
        return self._append([], "open", ordered=list(self.ordered),
                            ordered_sha256=self.ordered_sha256, probe_sha256=self.probe_sha256,
                            run_root=str(self.dir.resolve()))

    @staticmethod
    def _bindings(events):
        return [ev for ev in events if ev["event"] == "bound"]

    def _anchored(self, rec, events):
        bound = self._bindings(events)
        if rec is None:
            if bound:
                _refuse("journal names a binding but the record is missing")
            return None
        if (len(bound) != 1 or bound[0].get("record_sha256") != rec["record_sha256"]
                or bound[0].get("uuid") != rec["uuid"]):
            _refuse("record is not the one anchored in the lane journal")
        return rec

    # -- record -----------------------------------------------------------------------------
    def _read_record(self):
        try:
            raw = self.record_path.read_bytes()
        except FileNotFoundError:
            return None
        rec = _strict(raw, "record")
        keys = {"schema", "lane_id", "uuid", "ordered", "ordered_sha256", "lock_epoch",
                "probe_sha256", "producer_sha256", "observed_at", "bound_at", "record_sha256"}
        if type(rec) is not dict or set(rec) != keys or rec["schema"] != SCHEMA:
            _refuse("record schema")
        body = {k: v for k, v in rec.items() if k != "record_sha256"}
        if rec["record_sha256"] != hashlib.sha256(_canon(body)).hexdigest():
            _refuse("record digest")
        if rec["ordered"] != list(self.ordered) or rec["ordered_sha256"] != self.ordered_sha256:
            _refuse("record frozen set differs")
        if rec["lane_id"] != self.lane_id or rec["producer_sha256"] != self.probe_sha256:
            _refuse("record belongs to another lane or producer")
        if type(rec["uuid"]) is not str or rec["uuid"] not in self.ordered:
            _refuse("record UUID not in the frozen set")
        return rec

    def _write_record(self, rec) -> None:
        data = json.dumps(rec, indent=2, sort_keys=True, allow_nan=False).encode() + b"\n"
        tmp = self.dir / f".lane_binding.{self._epoch}.tmp"
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(fd, "wb", closefd=False) as fh:
                fh.write(data)
                fh.flush()
            os.fsync(fd)
        finally:
            os.close(fd)
        try:
            os.link(tmp, self.record_path)  # fails if a record exists: written once
        except FileExistsError:
            _refuse("record appeared concurrently")
        finally:
            tmp.unlink()
        _fsync_dir(self.dir)
        if self.record_path.read_bytes() != data:
            _refuse("record read-back differs")

    # -- entry points -----------------------------------------------------------------------
    def entry(self, probe):
        """Bound UUID if usable now, else ``None`` (hold this entry). Raises on any refusal."""
        rows, observed_at, probe_sha = self._probe(probe)
        events = self._open_journal(self._read_journal())
        rec = self._anchored(self._read_record(), events)
        if rec is None:  # first_k: no record, no binding, no acquisition, no campaign start
            if any(ev["event"] in START_EVENTS for ev in events):
                _refuse("journal shows an acquisition or campaign start; first_k refused")
            if self._prior_starts is not None:
                starts = self._prior_starts()
                if type(starts) is not list:
                    _refuse("prior_starts must return a list")
                if starts:
                    _refuse(f"durable records show a start for this lane; first_k refused: "
                            f"{starts[:4]!r}")
            try:
                u = choose(list(self.ordered), rows, None, True)
            except (KeyError, TypeError) as exc:
                _refuse(f"incomplete probe ({exc!r})")
            if u is None:
                return None
            body = dict(schema=SCHEMA, lane_id=self.lane_id, uuid=u, ordered=list(self.ordered),
                        ordered_sha256=self.ordered_sha256, lock_epoch=self._epoch,
                        probe_sha256=probe_sha, producer_sha256=self.probe_sha256,
                        observed_at=observed_at, bound_at=self._now())
            body["record_sha256"] = hashlib.sha256(_canon(body)).hexdigest()
            self._write_record(body)
            events = self._append(events, "bound", uuid=u, record_sha256=body["record_sha256"])
            rec = self._anchored(self._read_record(), events)  # revalidate before first use
            if rec != body:
                _refuse("record revalidation")
        u = rec["uuid"]
        return u if _idle(rows[u], u) else None

    def note(self, event, uuid, **fields):
        """Append an acquisition, campaign start or release for the bound card (under the lock)."""
        if event not in NOTE_EVENTS:
            _refuse(f"unknown lane event {event!r}")
        if set(fields) & {"schema", "seq", "prev", "lane_id", "event", "lock_epoch", "at"}:
            _refuse("reserved journal field")
        events = self._read_journal()
        rec = self._anchored(self._read_record(), events)
        if rec is None or uuid != rec["uuid"]:
            _refuse("lane event for a card that is not the bound one")
        self._append(events, event, uuid=uuid, **fields)

    def bound(self):
        """The durable, journal-anchored bound UUID, or ``None`` before K. Read-only."""
        rec = self._anchored(self._read_record(), self._read_journal())
        return None if rec is None else rec["uuid"]


def _idle(row, u) -> bool:
    """The add. 67 per-card test for an existing binding (``choose`` is not called again)."""
    if row["uuid"] != u or row["mapping_verified"] is not True:
        _refuse("alias or changed hardware")
    values = [row[k] for k in FIELDS]
    if any(type(x) is not int or x < 0 for x in values):
        _refuse("incomplete probe")
    return not any(values)
