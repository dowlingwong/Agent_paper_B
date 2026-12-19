"""§4F single-card lane binder (compute/20261219-75 addenda 67 and 71 B4). Inactive.

``choose`` is the published add. 67 rule (``reports/20261219-75-67/selection.py`` on coord/compute
e2ac237e7), unchanged. ``LaneBinder`` is the only caller and owns every lane-binding decision:

* every operation runs under an exclusive ``flock`` with a fresh random lock epoch;
* ``first_k`` is derived from the absence of the durable record, never passed by the caller;
* ``choose`` is never called once a record exists; later entries only re-check the bound UUID;
* the record is written once (exclusive create), and the file and its directory are fsynced
  before ``entry`` returns a UUID, so before any acquisition;
* the record is read back and revalidated before first use and at every later entry;
* a probe from another lock epoch, from the future or older than ``MAX_PROBE_AGE_S`` is refused;
* a record whose UUID or ordered set is not the frozen set is refused.

``entry`` returns the bound UUID when the card is idle now, or ``None`` (hold this entry; never
substitute). Every refusal is a ``ValueError``; the caller treats any exception as a hold.
Nothing here probes a GPU, opens a transport or acquires a lease.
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

SCHEMA = "b4f-lane-binding-v1"
MAX_PROBE_AGE_S = 60.0  # candidate; frozen in 8h r3
FIELDS = ("processes", "contexts", "excess_memory_bytes", "leases", "utilization")
_UUID = r'GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}'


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


def _frozen(ordered):
    if type(ordered) not in (list, tuple):
        _refuse("frozen set must be a list")
    ordered = tuple(ordered)
    if not ordered or len(ordered) > 4 or len(set(ordered)) != len(ordered):
        _refuse("invalid frozen set")
    if any(type(u) is not str or not re.fullmatch(_UUID, u) for u in ordered):
        _refuse("physical UUID required")
    return ordered


def _fsync_dir(path: Path) -> None:
    fd = os.open(path, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


class LaneBinder:
    def __init__(self, state_dir, ordered, *, max_probe_age_s=MAX_PROBE_AGE_S, clock=time.time):
        self.ordered = _frozen(ordered)
        if (type(max_probe_age_s) is not float or not math.isfinite(max_probe_age_s)
                or not 0 < max_probe_age_s <= MAX_PROBE_AGE_S):
            _refuse("probe age limit outside the frozen maximum")
        self.max_age = max_probe_age_s
        self.dir = Path(state_dir)
        self.record_path = self.dir / "lane_binding.json"
        self.lock_path = self.dir / "lane_binding.lock"
        self.ordered_sha256 = hashlib.sha256(_canon(list(self.ordered))).hexdigest()
        self._clock = clock
        self._epoch = None

    # -- lock -------------------------------------------------------------------------------
    @contextlib.contextmanager
    def locked(self):
        """Exclusive, non-blocking, non-reentrant. Yields the fresh lock epoch for the probe."""
        if self._epoch is not None:
            _refuse("lock is not reentrant")
        if not self.dir.is_dir():
            _refuse("state directory missing")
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

    # -- probe ------------------------------------------------------------------------------
    def _probe(self, probe):
        if self._epoch is None:
            _refuse("not under the lane lock")
        if type(probe) is not dict or set(probe) != {"lock_epoch", "observed_at", "rows"}:
            _refuse("malformed probe")
        if type(probe["lock_epoch"]) is not str or probe["lock_epoch"] != self._epoch:
            _refuse("probe from another lock epoch")
        at = probe["observed_at"]
        if type(at) is not float or not math.isfinite(at):
            _refuse("probe time missing")
        age = self._clock() - at
        if not 0.0 <= age <= self.max_age:
            _refuse(f"probe age {age!r} s outside [0, {self.max_age}]")
        rows = probe["rows"]
        if type(rows) is not dict or set(rows) != set(self.ordered):
            _refuse("probe must cover exactly the frozen set")
        for u, row in rows.items():
            if type(row) is not dict or set(row) != {"uuid", "mapping_verified", *FIELDS}:
                _refuse(f"malformed probe row {u}")
        return rows, hashlib.sha256(_canon(probe)).hexdigest()

    # -- record -----------------------------------------------------------------------------
    def _read_record(self):
        try:
            raw = self.record_path.read_bytes()
        except FileNotFoundError:
            return None
        try:
            rec = json.loads(raw, object_pairs_hook=_unique, parse_constant=_no_constant)
        except json.JSONDecodeError:
            _refuse("record unreadable")
        keys = {"schema", "uuid", "ordered", "ordered_sha256", "lock_epoch", "probe_sha256",
                "observed_at", "bound_at", "record_sha256"}
        if type(rec) is not dict or set(rec) != keys or rec["schema"] != SCHEMA:
            _refuse("record schema")
        body = {k: v for k, v in rec.items() if k != "record_sha256"}
        if rec["record_sha256"] != hashlib.sha256(_canon(body)).hexdigest():
            _refuse("record digest")
        if rec["ordered"] != list(self.ordered) or rec["ordered_sha256"] != self.ordered_sha256:
            _refuse("record frozen set differs")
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

    # -- the only entry point ---------------------------------------------------------------
    def entry(self, probe):
        """Bound UUID if usable now, else ``None`` (hold this entry). Raises on any refusal."""
        rows, probe_sha = self._probe(probe)
        rec = self._read_record()
        if rec is None:  # first_k: no durable record
            try:
                u = choose(list(self.ordered), rows, None, True)
            except (KeyError, TypeError) as exc:
                _refuse(f"incomplete probe ({exc!r})")
            if u is None:
                return None
            body = dict(schema=SCHEMA, uuid=u, ordered=list(self.ordered),
                        ordered_sha256=self.ordered_sha256, lock_epoch=self._epoch,
                        probe_sha256=probe_sha, observed_at=probe["observed_at"],
                        bound_at=float(self._clock()))
            body["record_sha256"] = hashlib.sha256(_canon(body)).hexdigest()
            self._write_record(body)
            rec = self._read_record()  # revalidate before first use
            if rec != body:
                _refuse("record revalidation")
        u = rec["uuid"]
        return u if _idle(rows[u], u) else None

    def bound(self):
        """The durable bound UUID, or ``None`` before K. Read-only; needs no lock."""
        rec = self._read_record()
        return None if rec is None else rec["uuid"]


def _idle(row, u) -> bool:
    """The add. 67 per-card test for an existing binding (``choose`` is not called again)."""
    if row["uuid"] != u or row["mapping_verified"] is not True:
        _refuse("alias or changed hardware")
    values = [row[k] for k in FIELDS]
    if any(type(x) is not int or x < 0 for x in values):
        _refuse("incomplete probe")
    return not any(values)
