#!/usr/bin/env python3
"""D.3c launch-08 proposer auto-release watchdog (TASL-7 side).

Runs next to the pinned TASL-7 proposer and serves a token-protected
POST /release on the Tailscale interface.  On a request it terminates the
pinned health adapter and llama-server (SIGTERM, bounded wait, SIGKILL only
if a process ignores SIGTERM), waits for the proposer wrapper to record
ended_utc/held_seconds in gpu-lease.json (or writes that fallback itself),
verifies the gpu0.lock flock is free and writes release-record.json.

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
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

DEFAULT_ADAPTER_MARKER = "d3c_health_adapter.py"
DEFAULT_SERVER_MARKER = "llama-server"


def utc_now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def utc_text(value: dt.datetime) -> str:
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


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


def release(proposer_dir: Path, lease_path: Path, adapter_marker: str, server_marker: str) -> dict:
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
    args = parser.parse_args(argv)
    proposer_dir = Path(args.proposer_dir)
    lease_path = Path(args.lease)
    token = Path(args.token_file).read_text(encoding="utf-8").strip()
    if not token:
        raise SystemExit("empty release token")

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, *_args):
            return

        def _json(self, code: int, payload: dict) -> None:
            body = (json.dumps(payload, sort_keys=True) + "\n").encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path != "/health":
                self._json(404, {"status": "not_found"})
                return
            self._json(200, {"status": "ok", "pid": os.getpid(),
                             "proposer_dir": str(proposer_dir),
                             "lease_path": str(lease_path)})

        def do_POST(self):
            if self.path != "/release":
                self._json(404, {"status": "not_found"})
                return
            if self.headers.get("X-D3C-Release-Token") != token:
                self._json(403, {"status": "forbidden"})
                return
            try:
                result = release(proposer_dir, lease_path, args.adapter_marker, args.server_marker)
            except Exception as exc:  # keep the request response readable; record failure
                result = {"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"}
                (proposer_dir / "release-record.json").write_text(
                    json.dumps(result, indent=1, sort_keys=True) + "\n", encoding="utf-8")
            self._json(200 if result.get("status") == "RELEASED" else 500, result)
            self.close_connection = True
            Handler.released = True

    Handler.released = False
    httpd = HTTPServer((args.bind, args.port), Handler)
    print(f"D3C_PROPOSER_RELEASE_WATCHDOG_READY bind={args.bind}:{args.port} pid={os.getpid()}", flush=True)
    try:
        while not getattr(Handler, "released", False):
            httpd.handle_request()
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
