"""Durable §4F record writes (compute/20261219-75 add. 128 item 2; Science trace r3 item 4, D10). INACTIVE.

Nothing on the launch path imports this module until Local's review and Science's recheck. It provides:

* ``atomic_json_durable``: write a temporary file, ``fsync`` it, rename it over the target and ``fsync`` the
  directory, so that after a return the record survives a process kill and a host crash;
* ``DurableLog``: an append-only, hash-chained JSON-lines journal. Every append is ``fsync``ed (file, and the
  directory on creation) before it returns. A reader verifies the chain and treats a torn final line (a kill
  inside ``write``) as absent, never as a record. Any other damage (a broken chain, a bad line before the
  end, a duplicate sequence number) is a ``DurabilityError``: the caller must STOP, never guess.

No experiment, launch, contact or spending is performed here.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Any, Iterable, Mapping

GENESIS = "0" * 64
LOG_SCHEMA = "b4f_durable_log/v1"


class DurabilityError(RuntimeError):
    """A durable record is damaged or ambiguous; the consumer must STOP."""


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha256_doc(obj: Any) -> str:
    return hashlib.sha256(canonical(obj)).hexdigest()


def fsync_dir(path: Path) -> None:
    fd = os.open(str(path), os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def atomic_json_durable(path: str | Path, data: Mapping[str, Any]) -> str:
    """Write ``data`` durably to ``path``; return the SHA-256 of the canonical document."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    payload = (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        view = memoryview(payload)
        while view:
            n = os.write(fd, view)
            view = view[n:]
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    fsync_dir(path.parent)
    return sha256_doc(data)


def _refuse_constant(name: str) -> Any:
    """add. 130 D1: NaN and +/-Infinity are not JSON; a journal or record holding one is damaged."""
    raise DurabilityError(f"non-JSON constant {name}")


def read_json_strict(path: str | Path) -> Any:
    def no_dups(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise DurabilityError(f"duplicate key {key!r} in {path}")
            out[key] = value
        return out
    try:
        return json.loads(Path(path).read_text(), object_pairs_hook=no_dups,
                          parse_constant=_refuse_constant)
    except DurabilityError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise DurabilityError(f"{path}: {type(exc).__name__}: {exc}") from exc


class DurableLog:
    """Append-only hash-chained journal. One writer per log (the owner); any number of readers."""

    def __init__(self, path: str | Path, *, name: str):
        self.path = Path(path)
        self.name = str(name)

    # ---- reading ----
    def read(self) -> dict[str, Any]:
        """Return ``{"records": [...], "torn_tail": bool, "head": digest}``; raise on any other damage."""
        if not self.path.exists():
            return {"records": [], "torn_tail": False, "head": GENESIS}
        raw = self.path.read_bytes()
        lines = raw.split(b"\n")
        torn = False
        if lines and lines[-1] != b"":
            # The final line has no newline: a write was cut. It is never a record.
            torn = True
        body = lines[:-1]
        records: list[dict[str, Any]] = []
        prev = GENESIS
        for index, line in enumerate(body):
            try:
                rec = json.loads(line, parse_constant=_refuse_constant)
            except Exception as exc:  # noqa: BLE001
                raise DurabilityError(f"{self.path}: line {index + 1} unreadable: {exc}") from exc
            if not isinstance(rec, dict) or rec.get("schema") != LOG_SCHEMA or rec.get("log") != self.name:
                raise DurabilityError(f"{self.path}: line {index + 1} is not a {self.name} record")
            if rec.get("seq") != index or rec.get("prev") != prev:
                raise DurabilityError(f"{self.path}: chain broken at line {index + 1}")
            body_doc = {k: v for k, v in rec.items() if k != "digest"}
            try:
                # add. 130 D1: any digest failure is damage, never a crash of the reader.
                digest = sha256_doc(body_doc)
            except Exception as exc:  # noqa: BLE001
                raise DurabilityError(f"{self.path}: line {index + 1} not digestible: {exc}") from exc
            if rec.get("digest") != digest:
                raise DurabilityError(f"{self.path}: digest mismatch at line {index + 1}")
            prev = rec["digest"]
            records.append(rec)
        return {"records": records, "torn_tail": torn, "head": prev}

    # ---- writing ----
    def append(self, event: str, **fields: Any) -> dict[str, Any]:
        state = self.read()
        if state["torn_tail"]:
            self._truncate_torn_tail()
        created = not self.path.exists()
        rec = {"schema": LOG_SCHEMA, "log": self.name, "seq": len(state["records"]),
               "prev": state["head"], "event": str(event), **fields}
        rec["digest"] = sha256_doc(rec)
        line = canonical(rec) + b"\n"
        self.path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(str(self.path), os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o644)
        try:
            view = memoryview(line)
            while view:
                n = os.write(fd, view)
                view = view[n:]
            os.fsync(fd)
        finally:
            os.close(fd)
        if created:
            fsync_dir(self.path.parent)
        return rec

    def _truncate_torn_tail(self) -> None:
        raw = self.path.read_bytes()
        keep = raw[: raw.rfind(b"\n") + 1]
        fd = os.open(str(self.path), os.O_WRONLY)
        try:
            os.ftruncate(fd, len(keep))
            os.fsync(fd)
        finally:
            os.close(fd)

    def events(self, kind: str | Iterable[str] | None = None) -> list[dict[str, Any]]:
        records = self.read()["records"]
        if kind is None:
            return records
        kinds = {kind} if isinstance(kind, str) else set(kind)
        return [r for r in records if r["event"] in kinds]
