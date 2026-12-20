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
journals nothing. ``stop()`` runs first in ``LaneSession.release``: SIGTERM to each process group,
SIGKILL after ``stop_timeout_s``, then each group must be gone and each port closed. Any failure
raises, so the release is not journaled and the lease stays (fail-closed). ``record()`` is written
into the unit terminal and ``wrapper.json``.
"""
from __future__ import annotations

import hashlib
import http.client
import math
import os
import re
import shutil
import signal
import socket
import subprocess
import time
from pathlib import Path
from typing import Any, Callable, Mapping

HOST = "127.0.0.1"
SPEC_KEYS = frozenset({"name", "argv", "port", "ready_path", "ready_timeout_s", "stop_timeout_s",
                       "exe_sha256"})
MAX_READY_TIMEOUT_S = 900.0
MAX_STOP_TIMEOUT_S = 120.0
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


def validate_specs(specs: Any) -> list[dict]:
    if not isinstance(specs, list) or not specs:
        raise LaneServiceError("lane_services must be a non-empty list")
    out, names, ports = [], set(), set()
    for spec in specs:
        if not isinstance(spec, Mapping) or not {"name", "argv", "port"} <= set(spec) \
                or not set(spec) <= SPEC_KEYS:
            raise LaneServiceError(f"lane service spec keys must be {sorted(SPEC_KEYS)}")
        name, argv, port = spec["name"], spec["argv"], spec["port"]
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
                 log_dir: str | Path | None = None, clock: Callable[[], float] = time.monotonic):
        self.specs = validate_specs(specs)
        self.read_environ = read_environ
        self.log_dir = None if log_dir is None else Path(log_dir)
        self.clock = clock
        self.uuid: str | None = None
        self.procs: dict[str, subprocess.Popen] = {}
        self.started: list[dict] = []
        self.stopped: list[dict] = []

    def start(self, uuid: str) -> list[dict]:
        if type(uuid) is not str or not _UUID.fullmatch(uuid):
            raise LaneServiceError("bound card must be a physical GPU UUID")
        if self.procs or self.started:
            raise LaneServiceError("lane services were already started for this unit")
        if os.environ.get("CUDA_VISIBLE_DEVICES") != uuid:
            raise LaneServiceError("the wrapper environment is not bound to the lane card")
        self.uuid = uuid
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

    def stop(self) -> list[dict]:
        """Stop every started service; raise unless each group is gone and each port closed."""
        failures = []
        specs = {s["name"]: s for s in self.specs}
        for name, proc in reversed(list(self.procs.items())):
            spec = specs[name]
            pgid = proc.pid
            for sig, wait_s in ((signal.SIGTERM, spec["stop_timeout_s"]), (signal.SIGKILL, 10.0)):
                if not _group_alive(pgid) and proc.poll() is not None:
                    break
                try:
                    os.killpg(pgid, sig)
                except ProcessLookupError:
                    pass
                try:
                    proc.wait(timeout=wait_s)
                except subprocess.TimeoutExpired:
                    continue
                t0 = time.monotonic()
                while _group_alive(pgid) and time.monotonic() - t0 < wait_s:
                    time.sleep(0.05)
                if not _group_alive(pgid):
                    break
            gone = proc.poll() is not None and not _group_alive(pgid)
            closed = not _port_open(spec["port"])
            self.stopped.append({"name": name, "pid": proc.pid, "returncode": proc.returncode,
                                 "group_gone": gone, "port_closed": closed})
            if not (gone and closed):
                failures.append(name)
        if failures:
            raise LaneServiceError(f"lane services not verified stopped: {failures}")
        self.procs.clear()
        return list(self.stopped)

    def record(self) -> dict[str, Any]:
        return {"uuid": self.uuid, "started": list(self.started), "stopped": list(self.stopped),
                "running": sorted(self.procs)}
