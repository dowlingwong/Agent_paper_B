#!/usr/bin/env python3
"""D.3c proposer auto-release watchdog (TASL-7 side).

Runs next to the pinned TASL-7 proposer and serves a token-protected
POST /release on the Tailscale interface.  On a release request -- or when a
wrapper heartbeat stops arriving for --heartbeat-timeout-s seconds -- it
terminates the pinned health adapter and llama-server (SIGTERM, bounded wait,
SIGKILL only if a process ignores SIGTERM), waits for the proposer wrapper to
record ended_utc/held_seconds in gpu-lease.json (or writes that fallback
itself), verifies the gpu0.lock flock is free and writes release-record.json.

The first POST /heartbeat arms the heartbeat check.  Before that first
heartbeat the watchdog only serves /health and /release, so a proposer that is
staged and attested before the launch wrapper starts is never released by a
timeout.  A wrapper that is killed with SIGKILL stops heartbeating, so the
watchdog releases the proposer within --heartbeat-timeout-s seconds (default
20 s, leaving time for the bounded termination and lease check inside 60 s).
The wrapper-side sender is tools/d3c_proposer_heartbeat.py, which checks both
the wrapper and driver PIDs before every beat so a background shell loop cannot
outlive its wrapper.

The HTTP server is threaded and every connection has a 5 s socket timeout, so
a stalled heartbeat client cannot block the expiry check.  Each release runs
under one lock and records its trigger and heartbeat snapshot.

At startup the watchdog closes every inherited file descriptor above stderr.
In particular it must not keep an inherited gpu0.lock descriptor open: that
would keep the flock held and make the watchdog's own lease check report the
lease as busy after it had terminated the proposer.  Launch helpers should
also close the lease descriptor when starting the watchdog (for example
`9>&-`); closing inherited descriptors here is a second, self-contained guard.

No proposer file is modified except gpu-lease.json when the wrapper has not
recorded the end yet.  A GET /health endpoint exists for a pre-launch check.
"""
from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import json
import os
import signal
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DEFAULT_ADAPTER_MARKER = "d3c_health_adapter.py"
DEFAULT_SERVER_MARKER = "llama-server"
DEFAULT_HEARTBEAT_TIMEOUT_S = 20.0
# 20 s silence + 15 s SIGTERM wait + 5 s SIGKILL wait + 10 s lease wait +
# 0.25 s poll = 50.25 s before recording; the release stays inside 60 s.
MAX_HEARTBEAT_TIMEOUT_S = 20.0
HANDLER_TIMEOUT_S = 5.0


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def utc_text(value: dt.datetime) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def close_inherited_fds() -> list[int]:
    """Close all inherited descriptors above stderr and return the closed fds."""
    keep = {0, 1, 2}
    named: list[int] | None = None
    for virtual_dir in ("/proc/self/fd", "/dev/fd"):
        try:
            named = [int(name) for name in os.listdir(virtual_dir) if name.isdigit()]
            break
        except OSError:
            continue
    if named is None:
        try:
            import resource
            limit = int(resource.getrlimit(resource.RLIMIT_NOFILE)[0])
        except Exception:
            limit = 1024
        named = list(range(3, min(limit, 65536)))
    closed: list[int] = []
    for fd in sorted(set(named)):
        if fd in keep:
            continue
        try:
            os.close(fd)
        except OSError:
            continue
        closed.append(fd)
    return closed


def read_pid(path: Path) -> int | None:
    try:
        text = path.read_text(encoding="utf-8").strip()
        value = int(text)
        return value if value > 0 else None
    except (OSError, ValueError):
        return None


def proc_cmdline(pid: int) -> str:
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(
            "utf-8", errors="replace")
    except OSError:
        return ""


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    # A zombie still answers kill(0); treat it as gone for release purposes.
    try:
        state = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0]
        return state != "Z"
    except (OSError, IndexError):
        return True


def wait_gone(pids: list[int], timeout_s: float) -> list[int]:
    deadline = time.monotonic() + timeout_s
    remaining = [pid for pid in pids if alive(pid)]
    while remaining and time.monotonic() < deadline:
        time.sleep(0.1)
        remaining = [pid for pid in remaining if alive(pid)]
    return remaining


def wait_for_lease_end(path: Path, timeout_s: float) -> dict | None:
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            lease = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            lease = None
        if isinstance(lease, dict) and lease.get("ended_utc"):
            return lease
        time.sleep(0.1)
    return None


def write_lease_fallback(path: Path, now: dt.datetime) -> dict:
    try:
        lease = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(lease, dict):
            lease = {}
    except (OSError, json.JSONDecodeError):
        lease = {}
    started = lease.get("started_utc")
    held = None
    if isinstance(started, str):
        try:
            start = dt.datetime.strptime(started, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
            held = max(0.0, (now - start).total_seconds())
        except ValueError:
            held = None
    lease["ended_utc"] = utc_text(now)
    lease["held_seconds"] = held
    tmp = path.with_name(path.name + ".release.tmp")
    tmp.write_text(json.dumps(lease, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)
    return lease


class HeartbeatState:
    """Tracks wrapper heartbeats; the first one arms the timeout check."""

    def __init__(self, timeout_s: float):
        if timeout_s <= 0:
            raise ValueError("heartbeat timeout must be positive")
        self.timeout_s = float(timeout_s)
        self.last_monotonic: float | None = None
        self.last_utc: str | None = None
        self.first_utc: str | None = None
        self.count = 0
        self._lock = threading.Lock()

    def record(self) -> dict:
        with self._lock:
            now = time.monotonic()
            text = utc_text(utc_now())
            if self.first_utc is None:
                self.first_utc = text
            self.last_monotonic = now
            self.last_utc = text
            self.count += 1
        return self.snapshot()

    def armed(self) -> bool:
        with self._lock:
            return self.last_monotonic is not None

    def silence_s(self) -> float | None:
        with self._lock:
            if self.last_monotonic is None:
                return None
            return max(0.0, time.monotonic() - self.last_monotonic)

    def expired(self) -> bool:
        silence = self.silence_s()
        return silence is not None and silence >= self.timeout_s

    def snapshot(self) -> dict:
        with self._lock:
            silence = None if self.last_monotonic is None else max(
                0.0, time.monotonic() - self.last_monotonic)
            return {
                "armed": self.last_monotonic is not None,
                "count": self.count,
                "first_heartbeat_utc": self.first_utc,
                "last_heartbeat_utc": self.last_utc,
                "silence_s": None if silence is None else round(silence, 3),
                "timeout_s": self.timeout_s,
            }


def release(proposer_dir: Path, lease_path: Path, adapter_marker: str,
            server_marker: str, *, trigger: str = "http_release",
            heartbeat: HeartbeatState | None = None) -> dict:
    started = time.monotonic()
    now = utc_now()
    lease_record_path = proposer_dir / "gpu-lease.json"
    adapter_pid = read_pid(proposer_dir / "adapter.pid")
    server_pid = read_pid(proposer_dir / "server.pid")
    targets: dict[str, int] = {}
    errors: list[str] = []
    for role, pid, marker in (("adapter", adapter_pid, adapter_marker),
                              ("server", server_pid, server_marker)):
        if pid is None:
            errors.append(f"{role} pid file missing or malformed")
            continue
        if pid == os.getpid():
            errors.append(f"{role} pid equals watchdog pid")
            continue
        if not alive(pid):
            continue
        cmdline = proc_cmdline(pid)
        if marker not in cmdline:
            errors.append(f"{role} pid {pid} cmdline does not contain {marker!r}")
            continue
        targets[role] = pid
    for role, pid in targets.items():
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    remaining = wait_gone(list(targets.values()), 15.0)
    killed: list[int] = []
    for pid in remaining:
        try:
            os.kill(pid, signal.SIGKILL)
            killed.append(pid)
        except ProcessLookupError:
            pass
    if killed:
        remaining = wait_gone(killed, 5.0)
    lease = wait_for_lease_end(lease_record_path, 10.0)
    fallback_written = False
    if lease is None:
        lease = write_lease_fallback(lease_record_path, utc_now())
        fallback_written = True
    lock_free = False
    try:
        with lease_path.open("a+", encoding="utf-8") as handle:
            try:
                fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                lock_free = False
            else:
                fcntl.flock(handle.fileno(), fcntl.LOCK_UN)
                lock_free = True
    except OSError as exc:
        errors.append(f"cannot check lease lock: {exc}")
    finished = utc_now()
    record = {
        "schema": "d3c_proposer_release_record/v1",
        "trigger": trigger,
        "heartbeat": None if heartbeat is None else heartbeat.snapshot(),
        "requested_utc": utc_text(now),
        "finished_utc": utc_text(finished),
        "release_elapsed_s": round(time.monotonic() - started, 3),
        "proposer_dir": str(proposer_dir),
        "lease_path": str(lease_path),
        "targets": targets,
        "sigkill_pids": killed,
        "remaining_pids": [pid for pid in targets.values() if alive(pid)],
        "lease": lease,
        "lease_fallback_written": fallback_written,
        "lease_lock_free": lock_free,
        "errors": errors,
        "status": "RELEASED" if not errors and lock_free and not any(
            alive(pid) for pid in targets.values()) else "FAILED",
    }
    (proposer_dir / "release-record.json").write_text(
        json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return record


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--proposer-dir", required=True)
    parser.add_argument("--lease", required=True)
    parser.add_argument("--bind", required=True)
    parser.add_argument("--port", required=True, type=int)
    parser.add_argument("--token-file", required=True)
    parser.add_argument("--adapter-marker", default=DEFAULT_ADAPTER_MARKER)
    parser.add_argument("--server-marker", default=DEFAULT_SERVER_MARKER)
    parser.add_argument("--heartbeat-timeout-s", type=float,
                        default=DEFAULT_HEARTBEAT_TIMEOUT_S)
    args = parser.parse_args(argv)
    if not 0 < args.heartbeat_timeout_s <= MAX_HEARTBEAT_TIMEOUT_S:
        parser.error(f"--heartbeat-timeout-s must be in (0, {MAX_HEARTBEAT_TIMEOUT_S:g}]")
    close_inherited_fds()
    proposer_dir = Path(args.proposer_dir)
    lease_path = Path(args.lease)
    token = Path(args.token_file).read_text(encoding="utf-8").strip()
    if not token:
        raise SystemExit("empty release token")
    heartbeats = HeartbeatState(args.heartbeat_timeout_s)
    release_lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        timeout = HANDLER_TIMEOUT_S

        def log_message(self, *_args):
            return

        def _json(self, code: int, payload: dict) -> None:
            body = (json.dumps(payload, sort_keys=True) + "\n").encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _authorized(self) -> bool:
            if self.headers.get("X-D3C-Release-Token") == token:
                return True
            self._json(403, {"status": "forbidden"})
            self.close_connection = True
            return False

        def do_GET(self):
            if self.path != "/health":
                self._json(404, {"status": "not_found"})
                self.close_connection = True
                return
            payload = {"status": "ok", "pid": os.getpid(),
                       "proposer_dir": str(proposer_dir),
                       "lease_path": str(lease_path),
                       "released": bool(getattr(Handler, "released", False)),
                       "heartbeat": heartbeats.snapshot()}
            self._json(200, payload)
            self.close_connection = True

        def do_POST(self):
            if self.path == "/heartbeat":
                if not self._authorized():
                    return
                info = heartbeats.record()
                self._json(200, {"status": "ok", "heartbeat": info})
                self.close_connection = True
                return
            if self.path != "/release":
                self._json(404, {"status": "not_found"})
                self.close_connection = True
                return
            if not self._authorized():
                return
            result = trigger_release("http_release", record_trigger=True)
            self._json(200 if result.get("status") == "RELEASED" else 500, result)
            self.close_connection = True

    Handler.released = False

    def trigger_release(trigger: str, *, record_trigger: bool = False) -> dict:
        with release_lock:
            if Handler.released:
                try:
                    existing = json.loads((proposer_dir / "release-record.json").read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    existing = None
                if isinstance(existing, dict):
                    return existing
                return {"status": "FAILED", "trigger": trigger,
                        "error": "already released and release-record.json is unreadable"}
            try:
                result = release(proposer_dir, lease_path, args.adapter_marker,
                                 args.server_marker, trigger=trigger,
                                 heartbeat=heartbeats)
            except Exception as exc:  # keep the request response readable; record failure
                result = {"status": "FAILED", "trigger": trigger,
                          "error": f"{type(exc).__name__}: {exc}"}
                (proposer_dir / "release-record.json").write_text(
                    json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            Handler.released = True
            return result

    httpd = ThreadingHTTPServer((args.bind, args.port), Handler)
    httpd.allow_reuse_address = True
    # Poll with a short accept timeout so wrapper heartbeat silence is checked
    # even when no HTTP request arrives.
    httpd.timeout = 0.25
    print(f"D3C_PROPOSER_RELEASE_WATCHDOG_READY bind={args.bind}:{args.port} pid={os.getpid()} "
          f"heartbeat_timeout_s={args.heartbeat_timeout_s:g} "
          f"handler_timeout_s={HANDLER_TIMEOUT_S:g}", flush=True)
    try:
        while not Handler.released:
            httpd.handle_request()
            if Handler.released or not heartbeats.expired():
                continue
            silence = heartbeats.silence_s()
            result = trigger_release("heartbeat_timeout")
            print(f"D3C_PROPOSER_RELEASE_WATCHDOG_HEARTBEAT_TIMEOUT silence_s={silence:.3f} "
                  f"status={result.get('status')} release_elapsed_s={result.get('release_elapsed_s')}",
                  flush=True)
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
