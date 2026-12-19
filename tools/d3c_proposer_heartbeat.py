#!/usr/bin/env python3
"""D.3c wrapper-tied heartbeat sender for the TASL-7 release watchdog.

The wrapper runs this helper on TASL-2 while the driver is alive.  Before
every POST it checks that both the wrapper PID and the driver PID still exist,
are not zombies, and match the wrapper/driver process-identity tokens supplied
by the wrapper.  If either is gone or changed it stops sending; this closes the
launch-08 gap where a background shell loop could keep beating after the
wrapper was SIGKILLed, so the TASL-7 watchdog would stay armed forever.

A failed health-send is logged (never the token) and retried at the next
interval; after --max-failures consecutive failures the helper exits nonzero
so the wrapper can alert and rely on its own release trap plus G8-2.  A dead
wrapper or driver is a clean stop (exit 0, no further beats), which lets the
watchdog release the proposer through its heartbeat timeout.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


def utc_text() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def process_alive(pid: int) -> bool:
    if not isinstance(pid, int) or pid <= 0:
        return False
    if pid == os.getpid():
        return True
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    try:
        state = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()[0]
        return state != "Z"
    except (OSError, IndexError):
        return True


def process_identity(pid: int) -> str | None:
    """PID-reuse-resistant process identity, same token scheme as the wrapper."""
    if not isinstance(pid, int) or pid <= 0:
        return None
    try:
        fields = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8").rsplit(")", 1)[1].split()
        if len(fields) > 19 and fields[0] != "Z":
            return f"proc:{fields[19]}"
    except (OSError, IndexError):
        pass
    try:
        import psutil  # optional; present on the desk venv, absent on some hosts
        created = psutil.Process(pid).create_time()
        return f"psutil:{created:.6f}"
    except Exception:
        pass
    try:
        output = subprocess.check_output(["ps", "-o", "lstart=", "-p", str(pid)],
                                         text=True, stderr=subprocess.DEVNULL, timeout=2.0).strip()
        if output:
            return f"ps:{output}"
    except (OSError, subprocess.SubprocessError):
        pass
    return None


def send_heartbeat(url: str, token: str, wrapper_pid: int, driver_pid: int,
                   timeout_s: float) -> tuple[int, dict]:
    url = url.rstrip("/") + "/heartbeat"
    body = json.dumps({"wrapper_pid": int(wrapper_pid),
                       "driver_pid": int(driver_pid)}).encode()
    request = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json",
                 "X-D3C-Release-Token": token})
    with urllib.request.urlopen(request, timeout=timeout_s) as response:
        raw = response.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw)
        except json.JSONDecodeError:
            payload = {"status": "unparsed", "raw": raw[:200]}
        return int(response.status), payload


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--token-file", required=True)
    parser.add_argument("--wrapper-pid", required=True, type=int)
    parser.add_argument("--driver-pid", required=True, type=int)
    parser.add_argument("--wrapper-identity", default=None)
    parser.add_argument("--driver-identity", default=None)
    parser.add_argument("--interval", type=float, default=5.0)
    parser.add_argument("--timeout", type=float, default=5.0)
    parser.add_argument("--max-failures", type=int, default=3)
    parser.add_argument("--once", action="store_true")
    args = parser.parse_args(argv)
    if not 0 < args.interval <= 60:
        parser.error("--interval must be in (0, 60]")
    if not 0 < args.timeout <= 20:
        parser.error("--timeout must be in (0, 20]")
    if args.max_failures <= 0:
        parser.error("--max-failures must be positive")
    token = Path(args.token_file).read_text(encoding="utf-8").strip()
    if not token:
        raise SystemExit("empty heartbeat token")

    failures = 0
    while True:
        if not process_alive(args.wrapper_pid):
            print(f"{utc_text()} HEARTBEAT_STOPPED wrapper_pid={args.wrapper_pid} reason=wrapper_gone",
                  file=sys.stderr, flush=True)
            return 0
        if not process_alive(args.driver_pid):
            print(f"{utc_text()} HEARTBEAT_STOPPED driver_pid={args.driver_pid} reason=driver_gone",
                  file=sys.stderr, flush=True)
            return 0
        if args.wrapper_identity is not None and \
                process_identity(args.wrapper_pid) != args.wrapper_identity:
            print(f"{utc_text()} HEARTBEAT_STOPPED wrapper_pid={args.wrapper_pid} "
                  "reason=wrapper_identity_changed", file=sys.stderr, flush=True)
            return 0
        if args.driver_identity is not None and \
                process_identity(args.driver_pid) != args.driver_identity:
            print(f"{utc_text()} HEARTBEAT_STOPPED driver_pid={args.driver_pid} "
                  "reason=driver_identity_changed", file=sys.stderr, flush=True)
            return 0
        try:
            # A hung heartbeat request must not block PID checks forever; the
            # timeout is bounded by --timeout <= 20 s.
            code, payload = send_heartbeat(args.url, token, args.wrapper_pid,
                                           args.driver_pid, args.timeout)
            if code != 200:
                failures += 1
                print(f"{utc_text()} HEARTBEAT_FAILED code={code} returncode=0 failures={failures}",
                      file=sys.stderr, flush=True)
            else:
                if failures > 0:
                    print(f"{utc_text()} HEARTBEAT_OK recovered={failures} code={code}",
                          file=sys.stderr, flush=True)
                failures = 0
        except (OSError, urllib.error.URLError, urllib.error.HTTPError, ValueError) as exc:
            failures += 1
            print(f"{utc_text()} HEARTBEAT_FAILED error={type(exc).__name__} failures={failures}",
                  file=sys.stderr, flush=True)
        if args.once:
            return 0 if failures == 0 else 1
        if failures >= args.max_failures:
            print(f"{utc_text()} HEARTBEAT_FATAL failures={failures}", file=sys.stderr, flush=True)
            return 1
        # Keep the cadence but stop early when a PID disappears during sleep.
        deadline = time.monotonic() + args.interval
        while time.monotonic() < deadline:
            if not process_alive(args.wrapper_pid) or not process_alive(args.driver_pid):
                break
            time.sleep(min(0.2, max(0.0, deadline - time.monotonic())))


if __name__ == "__main__":
    raise SystemExit(main())
