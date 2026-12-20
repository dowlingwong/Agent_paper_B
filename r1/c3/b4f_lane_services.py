"""§4F lane GPU services (compute/20261219-75 addendum 82 C9). Inactive until launch.

The processes that use the GPU for one unit, the llama-server proposer and the Kev K/P sidecars,
run on the lane's card only. The job wrapper starts them **inside the lease**: in the
``acquire_card`` callback of ``LaneSession.acquire``, after the lease entry exists and
``CUDA_VISIBLE_DEVICES`` is the UUID the binder returned, and before ``acquisition`` is journaled.
For each configured service, in order:

* argv is the launch-config list (no shell); the environment is the wrapper's own with
  ``CUDA_VISIBLE_DEVICES`` set to the bound UUID; the process gets its own session (process group);
* readiness: a TCP connect to ``127.0.0.1:<port>`` and, when ``ready_path`` is given, an HTTP GET
  answering 200, within ``ready_timeout_s``; the process must still be alive;
* ``/proc/<pid>/environ`` must hold exactly one ``CUDA_VISIBLE_DEVICES=`` entry, equal to the bound
  UUID (the check ``a4_run.py`` makes for §4A);
* argv[0] is hashed and must equal ``exe_sha256`` when the spec pins it.

A failed start stops everything already started and raises; ``acquire`` then removes the lease and
journals nothing. ``stop()`` runs first in ``LaneSession.release``: SIGTERM to every process group
at once, SIGKILL to the survivors after the wait, then each group must be gone and each port
closed. Any failure raises, so the release is not journaled and the lease stays (fail-closed).
``record()`` is written into the unit terminal and ``wrapper.json``.

Add. 84 C10 (releases reach the services). The services run in their own sessions, so a release
signalled to the job's process group misses them. Therefore:

* the job wrapper wraps every release callback (runner stop hook, bounded release and the
  in-process dead-man) so that ``stop_for_release()`` runs **before** the bound release command;
  its waits (``RELEASE_TERM_WAIT_S`` + ``RELEASE_KILL_WAIT_S``) fit inside the shared release bound;
* with ``record_path``, each service's pid, pgid, process start identity and port are written
  durably (atomic, fsynced) right after the spawn and before readiness, so before the acquisition
  is journaled and before admission; the state changes are written as they happen;
* ``stop_from_record`` (CLI ``tools/b4f_lane_services_stop.py``) stops them from that record when
  the wrapper itself is gone (bound Ada release command, recovery row). It signals a group only
  when the recorded leader is the same process (pid and start identity) or the leader is gone and
  the group still exists (Linux never reuses a pid that is still a live process-group id).

Add. 84 C11: on the production path (``production=True``) every spec must give ``ready_path`` (a
real readiness endpoint answering 200; llama-server answers 503 while loading) and ``exe_sha256``.
"""
from __future__ import annotations

import hashlib
import http.client
import json
import math
import os
import re
import shutil
import signal
import socket
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable, Mapping

HOST = "127.0.0.1"
SPEC_KEYS = frozenset({"name", "argv", "port", "ready_path", "ready_timeout_s", "stop_timeout_s",
                       "exe_sha256"})
PRODUCTION_REQUIRED = ("ready_path", "exe_sha256")  # add. 84 C11
MAX_READY_TIMEOUT_S = 900.0
MAX_STOP_TIMEOUT_S = 120.0
RECORD_SCHEMA = "b4f_lane_services_record/v1"
# add. 84 C10: the stop inside a release callback must leave the bound release command its share of
# the shared 54 s callback bound (b4f_guards.RELEASE_CALL_BOUND_SECONDS); checked in the wrapper.
RELEASE_TERM_WAIT_S = 15.0
RELEASE_KILL_WAIT_S = 5.0
RELEASE_STOP_BOUND_S = RELEASE_TERM_WAIT_S + RELEASE_KILL_WAIT_S + 2.0  # + reap/port checks
_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_UUID = re.compile(r"GPU-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}")


class LaneServiceError(RuntimeError):
    """A lane GPU service could not be started, verified or stopped."""


def proc_environ(pid: int) -> bytes:
    """Production reader: the kernel's view of the process environment (Linux)."""
    return Path(f"/proc/{int(pid)}/environ").read_bytes()


def _finite(x, default, hi, what):
    x = default if x is None else x
    if type(x) not in (int, float) or isinstance(x, bool) or not math.isfinite(x) or not 0 < x <= hi:
        raise LaneServiceError(f"{what} must be a finite number in (0, {hi}]")
    return float(x)


def proc_identity(pid: int) -> str | None:
    """The process start identity of ``pid`` (``None`` when there is no such process).

    Linux (production): boot id plus field 22 (start time in clock ticks since boot) of
    ``/proc/<pid>/stat``. Darwin (the Mac test host): ``proc_pidinfo(PROC_PIDTBSDINFO)`` start
    time in seconds and microseconds.
    """
    stat = Path(f"/proc/{int(pid)}/stat")
    if Path("/proc/self/stat").exists():
        try:
            raw = stat.read_text()
        except (FileNotFoundError, ProcessLookupError):
            return None
        fields = raw[raw.rindex(")") + 2:].split()
        boot = Path("/proc/sys/kernel/random/boot_id").read_text().strip()
        return f"linux:{boot}:{fields[19]}"
    return _darwin_identity(int(pid))


def _darwin_identity(pid: int) -> str | None:
    import ctypes
    import ctypes.util
    import errno
    import struct
    lib = ctypes.CDLL(ctypes.util.find_library("proc") or "libproc.dylib", use_errno=True)
    buf = ctypes.create_string_buffer(136)  # sizeof(struct proc_bsdinfo)
    n = lib.proc_pidinfo(ctypes.c_int(pid), ctypes.c_int(3), ctypes.c_uint64(0), buf, ctypes.c_int(136))
    if n != 136:
        if ctypes.get_errno() == errno.ESRCH:
            return None
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return None
        except PermissionError:
            pass
        raise LaneServiceError(f"start identity of pid {pid} unreadable")
    sec, usec = struct.unpack_from("<QQ", buf.raw, 120)
    return f"darwin:{sec}.{usec:06d}"


def _write_json_durably(path: Path, data: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, indent=1, sort_keys=True) + "\n")
        fh.flush()
        os.fsync(fh.fileno())
    os.replace(tmp, path)
    fd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def validate_specs(specs: Any, *, production: bool = False) -> list[dict]:
    if not isinstance(specs, list) or not specs:
        raise LaneServiceError("lane_services must be a non-empty list")
    out, names, ports = [], set(), set()
    for spec in specs:
        if not isinstance(spec, Mapping) or not {"name", "argv", "port"} <= set(spec) \
                or not set(spec) <= SPEC_KEYS:
            raise LaneServiceError(f"lane service spec keys must be {sorted(SPEC_KEYS)}")
        name, argv, port = spec["name"], spec["argv"], spec["port"]
        if production:
            missing = [k for k in PRODUCTION_REQUIRED if spec.get(k) is None]
            if missing:
                raise LaneServiceError(f"{name!r}: production lane service needs {missing}")
        if type(name) is not str or not _NAME.fullmatch(name) or name in names:
            raise LaneServiceError(f"lane service name {name!r} invalid or duplicated")
        if not isinstance(argv, list) or not argv or not all(type(a) is str and a for a in argv):
            raise LaneServiceError(f"{name}: argv must be a non-empty list of strings")
        if type(port) is not int or not 1 <= port <= 65535 or port in ports:
            raise LaneServiceError(f"{name}: port must be a unique integer in [1, 65535]")
        ready_path = spec.get("ready_path")
        if ready_path is not None and (type(ready_path) is not str or not ready_path.startswith("/")):
            raise LaneServiceError(f"{name}: ready_path must be an absolute URL path")
        exe_sha = spec.get("exe_sha256")
        if exe_sha is not None and (type(exe_sha) is not str or not _HEX64.fullmatch(exe_sha)):
            raise LaneServiceError(f"{name}: exe_sha256 must be a SHA-256")
        names.add(name)
        ports.add(port)
        out.append({"name": name, "argv": list(argv), "port": port, "ready_path": ready_path,
                    "ready_timeout_s": _finite(spec.get("ready_timeout_s"), 300.0,
                                               MAX_READY_TIMEOUT_S, f"{name}: ready_timeout_s"),
                    "stop_timeout_s": _finite(spec.get("stop_timeout_s"), 30.0,
                                              MAX_STOP_TIMEOUT_S, f"{name}: stop_timeout_s"),
                    "exe_sha256": exe_sha})
    return out


def _resolve_exe(argv0: str) -> Path:
    found = argv0 if os.path.sep in argv0 else shutil.which(argv0)
    if not found or not Path(found).is_file():
        raise LaneServiceError(f"service executable {argv0!r} not found")
    return Path(found).resolve()


def _port_open(port: int) -> bool:
    try:
        with socket.create_connection((HOST, port), timeout=0.5):
            return True
    except OSError:
        return False


def _http_ok(port: int, path: str) -> bool:
    conn = http.client.HTTPConnection(HOST, port, timeout=2.0)
    try:
        conn.request("GET", path)
        return conn.getresponse().status == 200
    except (OSError, http.client.HTTPException):
        return False
    finally:
        conn.close()


def _group_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


class LaneServices:
    """Start, verify and stop the unit's GPU services on the bound card (C9)."""

    def __init__(self, specs: Any, *, read_environ: Callable[[int], bytes] = proc_environ,
                 log_dir: str | Path | None = None, clock: Callable[[], float] = time.monotonic,
                 record_path: str | Path | None = None,
                 identity: Callable[[int], str | None] = proc_identity,
                 production: bool = False, unit_id: str | None = None):
        self.specs = validate_specs(specs, production=production)
        self.read_environ = read_environ
        self.log_dir = None if log_dir is None else Path(log_dir)
        self.clock = clock
        self.record_path = None if record_path is None else Path(record_path)
        self.identity = identity
        self.unit_id = unit_id
        self.uuid: str | None = None
        self.procs: dict[str, subprocess.Popen] = {}
        self.started: list[dict] = []
        self.stopped: list[dict] = []
        self.durable: list[dict] = []  # add. 84 C10: one row per spawned service, in spawn order
        self._lock = threading.RLock()  # the main thread and the dead-man may both stop

    def _persist(self) -> None:
        if self.record_path is not None:
            _write_json_durably(self.record_path, {
                "schema": RECORD_SCHEMA, "unit_id": self.unit_id, "uuid": self.uuid,
                "host": HOST, "services": self.durable})

    def _set_state(self, name: str, state: str, **extra) -> None:
        for row in self.durable:
            if row["name"] == name:
                row.update(state=state, **extra)
        self._persist()

    def start(self, uuid: str) -> list[dict]:
        with self._lock:
            if type(uuid) is not str or not _UUID.fullmatch(uuid):
                raise LaneServiceError("bound card must be a physical GPU UUID")
            if self.procs or self.started or self.durable:
                raise LaneServiceError("lane services were already started for this unit")
            if os.environ.get("CUDA_VISIBLE_DEVICES") != uuid:
                raise LaneServiceError("the wrapper environment is not bound to the lane card")
            self.uuid = uuid
            self._persist()  # the record exists (empty) before the first spawn
            try:
                for spec in self.specs:
                    self._start_one(spec, uuid)
            except BaseException:
                try:
                    self.stop()
                except Exception:  # noqa: BLE001 - the start failure is the error to report
                    pass
                raise
            return list(self.started)

    def _start_one(self, spec: Mapping[str, Any], uuid: str) -> None:
        name, argv, port = spec["name"], spec["argv"], spec["port"]
        exe = _resolve_exe(argv[0])
        exe_sha = hashlib.sha256(exe.read_bytes()).hexdigest()
        if spec["exe_sha256"] is not None and exe_sha != spec["exe_sha256"]:
            raise LaneServiceError(f"{name}: executable {exe} sha256 {exe_sha} is not the pinned one")
        if _port_open(port):
            raise LaneServiceError(f"{name}: port {port} is already in use before the start")
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=uuid)
        out = subprocess.DEVNULL
        if self.log_dir is not None:
            self.log_dir.mkdir(parents=True, exist_ok=True)
            out = open(self.log_dir / f"{name}.log", "ab")  # noqa: SIM115 - closed below
        try:
            proc = subprocess.Popen(argv, env=env, stdin=subprocess.DEVNULL, stdout=out,
                                    stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
        finally:
            if out is not subprocess.DEVNULL:
                out.close()
        self.procs[name] = proc
        # add. 84 C10: durable before readiness, so before the acquisition note and admission.
        self.durable.append({"name": name, "pid": proc.pid, "pgid": proc.pid, "port": port,
                             "start_identity": self.identity(proc.pid), "exe": str(exe),
                             "exe_sha256": exe_sha, "state": "starting"})
        self._persist()
        t0 = self.clock()
        while True:
            if proc.poll() is not None:
                raise LaneServiceError(f"{name}: exited with rc {proc.returncode} before it was ready")
            if _port_open(port) and (spec["ready_path"] is None or _http_ok(port, spec["ready_path"])):
                break
            if self.clock() - t0 > spec["ready_timeout_s"]:
                raise LaneServiceError(f"{name}: not ready within {spec['ready_timeout_s']} s")
            time.sleep(0.05)
        try:
            raw = self.read_environ(proc.pid)
        except OSError as exc:
            raise LaneServiceError(f"{name}: environment of pid {proc.pid} unreadable: {exc}") from exc
        visible = [e for e in raw.split(b"\0") if e.startswith(b"CUDA_VISIBLE_DEVICES=")]
        if visible != [f"CUDA_VISIBLE_DEVICES={uuid}".encode()]:
            raise LaneServiceError(f"{name}: pid {proc.pid} CUDA_VISIBLE_DEVICES "
                                   f"{[v.decode(errors='replace') for v in visible]} is not the bound card")
        if proc.poll() is not None:
            raise LaneServiceError(f"{name}: exited with rc {proc.returncode} during verification")
        self.started.append({"name": name, "pid": proc.pid, "argv": list(argv), "port": port,
                             "exe": str(exe), "exe_sha256": exe_sha,
                             "environ_cuda_visible_devices": uuid, "environ_check": "exactly_bound_uuid",
                             "ready_path": spec["ready_path"],
                             "ready_after_s": round(self.clock() - t0, 3)})
        self._set_state(name, "verified")

    def stop(self, *, term_wait_s: float | None = None, kill_wait_s: float = 10.0) -> list[dict]:
        """Stop every started service; raise unless each group is gone and each port closed.

        SIGTERM goes to every live group at once; the survivors get SIGKILL after the longest
        ``stop_timeout_s`` (capped by ``term_wait_s``), then at most ``kill_wait_s`` to go.
        """
        with self._lock:
            if not self.procs:
                return list(self.stopped)
            specs = {s["name"]: s for s in self.specs}
            items = list(reversed(list(self.procs.items())))
            term = max(specs[n]["stop_timeout_s"] for n, _ in items)
            if term_wait_s is not None:
                term = min(term, float(term_wait_s))

            def alive(proc):
                return proc.poll() is None or _group_alive(proc.pid)

            for sig, wait_s in ((signal.SIGTERM, term), (signal.SIGKILL, float(kill_wait_s))):
                live = [p for _, p in items if alive(p)]
                if not live:
                    break
                for proc in live:
                    try:
                        os.killpg(proc.pid, sig)
                    except ProcessLookupError:
                        pass
                t0 = time.monotonic()
                while any(alive(p) for p in live) and time.monotonic() - t0 < wait_s:
                    time.sleep(0.05)
            failures = []
            for name, proc in items:
                gone = proc.poll() is not None and not _group_alive(proc.pid)
                closed = not _port_open(specs[name]["port"])
                self.stopped.append({"name": name, "pid": proc.pid, "returncode": proc.returncode,
                                     "group_gone": gone, "port_closed": closed})
                if gone and closed:
                    self._set_state(name, "stopped", returncode=proc.returncode)
                else:
                    failures.append(name)
            if failures:
                raise LaneServiceError(f"lane services not verified stopped: {failures}")
            self.procs.clear()
            return list(self.stopped)

    def stop_for_release(self) -> list[dict]:
        """Add. 84 C10: the stop that runs inside a release callback, before the release command."""
        return self.stop(term_wait_s=RELEASE_TERM_WAIT_S, kill_wait_s=RELEASE_KILL_WAIT_S)

    def record(self) -> dict[str, Any]:
        with self._lock:
            return {"uuid": self.uuid, "started": list(self.started), "stopped": list(self.stopped),
                    "running": sorted(self.procs),
                    "record_path": None if self.record_path is None else str(self.record_path)}


def stop_from_record(record_path: str | Path, *, term_wait_s: float = RELEASE_TERM_WAIT_S,
                     kill_wait_s: float = RELEASE_KILL_WAIT_S,
                     identity: Callable[[int], str | None] = proc_identity) -> dict[str, Any]:
    """Add. 84 C10: stop a unit's services from the durable record (the wrapper may be gone).

    Signals a group only when the recorded leader is the same process (pid and start identity), or
    when the leader is gone and the group still exists. A leader pid now held by another process
    is never signalled (that group is empty: its id was free for reuse). The record is updated.
    """
    path = Path(record_path)
    rec = json.loads(path.read_text(encoding="utf-8"))
    if rec.get("schema") != RECORD_SCHEMA or not isinstance(rec.get("services"), list):
        raise LaneServiceError(f"{path}: not a {RECORD_SCHEMA} record")
    targets, results = [], []
    for row in rec["services"]:
        if row.get("state") == "stopped":
            results.append({"name": row["name"], "action": "already_stopped"})
            continue
        pid = int(row["pid"])
        now = identity(pid)
        if now is not None and now != row.get("start_identity"):
            results.append({"name": row["name"], "action": "pid_reused_not_signalled"})
        elif now is None and not _group_alive(int(row["pgid"])):
            results.append({"name": row["name"], "action": "already_gone"})
        else:
            targets.append(row)
    for sig, wait_s in ((signal.SIGTERM, float(term_wait_s)), (signal.SIGKILL, float(kill_wait_s))):
        live = [r for r in targets if _group_alive(int(r["pgid"]))]
        if not live:
            break
        for r in live:
            try:
                os.killpg(int(r["pgid"]), sig)
            except ProcessLookupError:
                pass
        t0 = time.monotonic()
        while any(_group_alive(int(r["pgid"])) for r in live) and time.monotonic() - t0 < wait_s:
            time.sleep(0.05)
    for r in targets:
        results.append({"name": r["name"], "action": "signalled",
                        "group_gone": not _group_alive(int(r["pgid"]))})
    ok = True
    for row, res in ((row, next(x for x in results if x["name"] == row["name"]))
                     for row in rec["services"]):
        closed = not _port_open(int(row["port"]))
        res["port_closed"] = closed
        gone = res.get("group_gone", True)
        if gone and closed:
            row["state"] = "stopped"
            row.setdefault("stopped_by", "stop_from_record")
        else:
            ok = False
    _write_json_durably(path, rec)
    return {"record": str(path), "all_stopped": ok, "services": results}
