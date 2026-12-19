#!/usr/bin/env python3
"""Host-side process-tree hard limit for D.3c GPU units.

The wrapper mode (``--seconds N -- COMMAND ...``) tags every descendant process
with a unique environment variable, launches ``COMMAND`` and enforces the
wall-clock bound by terminating every process carrying the tag.  Termination is
by host-wide environment scan, not by process group or session, so a worker or
audit launched with ``start_new_session=True`` (or moved to a sibling cgroup)
cannot outlive the bound.

The sweeper mode (``--sweep-tag TAG --seconds N --parent-pid PID``) is a
companion used with a systemd scope: it sweeps processes tagged with ``TAG`` at
the deadline or when the parent wrapper disappears.  It does not kill itself.
"""
from __future__ import annotations

import argparse
import ctypes
import ctypes.util
import os
import signal
import subprocess
import sys
import time
import uuid

TAG_ENV = "PBC_HOST_HARD_LIMIT_TAG"
DEFAULT_GRACE_S = 5.0
POLL_S = 0.05


def _signal_pid(pid: int, signum: int) -> None:
    if pid <= 1 or pid == os.getpid():
        return
    try:
        os.kill(pid, signum)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def _tagged_linux(tag: str) -> set[int]:
    needle = f"{TAG_ENV}={tag}".encode()
    found: set[int] = set()
    try:
        names = os.listdir("/proc")
    except OSError:
        return found
    for name in names:
        if not name.isdigit():
            continue
        pid = int(name)
        if pid == os.getpid():
            continue
        try:
            with open(f"/proc/{pid}/environ", "rb") as handle:
                raw = handle.read()
        except OSError:
            continue
        if needle in raw.split(b"\0"):
            found.add(pid)
    return found


_mac_libproc = None
_mac_libc = None


def _mac_handles():
    global _mac_libproc, _mac_libc
    if _mac_libc is None:
        libc_path = ctypes.util.find_library("c")
        if libc_path:
            libc = ctypes.CDLL(libc_path)
            libc.sysctl.argtypes = [
                ctypes.POINTER(ctypes.c_int), ctypes.c_uint, ctypes.c_void_p,
                ctypes.POINTER(ctypes.c_size_t), ctypes.c_void_p, ctypes.c_size_t,
            ]
            libc.sysctl.restype = ctypes.c_int
            _mac_libc = libc
        else:
            _mac_libc = False
    if _mac_libproc is None:
        try:
            libproc = ctypes.CDLL("/usr/lib/libproc.dylib")
            libproc.proc_listallpids.argtypes = [ctypes.c_void_p, ctypes.c_int]
            libproc.proc_listallpids.restype = ctypes.c_int
            _mac_libproc = libproc
        except OSError:
            _mac_libproc = False
    return _mac_libproc, _mac_libc


def _mac_environ(pid: int) -> bytes | None:
    _libproc, libc = _mac_handles()
    if not libc:
        return None
    mib = (ctypes.c_int * 3)(1, 49, pid)  # CTL_KERN, KERN_PROCARGS2
    size = ctypes.c_size_t(0)
    if libc.sysctl(mib, 3, None, ctypes.byref(size), None, 0) != 0:
        return None
    if size.value <= 0 or size.value > 64 * 1024 * 1024:
        return None
    buf = ctypes.create_string_buffer(size.value)
    if libc.sysctl(mib, 3, buf, ctypes.byref(size), None, 0) != 0:
        return None
    return buf.raw[:size.value]


def _tagged_darwin(tag: str) -> set[int]:
    needle = f"{TAG_ENV}={tag}".encode()
    libproc, _libc = _mac_handles()
    found: set[int] = set()
    if libproc:
        count = libproc.proc_listallpids(None, 0)
        if count > 0:
            arr = (ctypes.c_int * (count + 64))()
            got = libproc.proc_listallpids(arr, ctypes.sizeof(arr))
            pids = [int(arr[index]) for index in range(max(0, min(got, count + 64)))] if got > 0 else []
        else:
            pids = []
    else:
        pids = []
    for pid in pids:
        if pid <= 1 or pid == os.getpid():
            continue
        raw = _mac_environ(pid)
        if raw and needle in raw.split(b"\0"):
            found.add(pid)
    return found


def _tagged_ps(tag: str) -> set[int]:
    needle = f"{TAG_ENV}={tag}"
    found: set[int] = set()
    try:
        out = subprocess.check_output(["ps", "eww", "-ax", "-o", "pid=,command="],
                                      text=True, stderr=subprocess.DEVNULL, timeout=5.0)
    except (OSError, subprocess.SubprocessError):
        return found
    for line in out.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        pid_text, _, rest = stripped.partition(" ")
        if not pid_text.isdigit() or int(pid_text) == os.getpid():
            continue
        if needle in rest:
            found.add(int(pid_text))
    return found


def find_tagged(tag: str) -> set[int]:
    if sys.platform.startswith("linux"):
        return _tagged_linux(tag)
    if sys.platform == "darwin":
        found = _tagged_darwin(tag)
        if found:
            return found
        return _tagged_ps(tag)
    return _tagged_ps(tag)


def _is_live(pid: int) -> bool:
    if sys.platform.startswith("linux"):
        try:
            with open(f"/proc/{pid}/stat", "rb") as handle:
                data = handle.read()
            state = data.rsplit(b")", 1)[1].split()[0]
            if state in (b"Z", b"X"):
                return False
        except (OSError, IndexError):
            pass
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def sweep_tag(tag: str, grace: float = DEFAULT_GRACE_S) -> set[int]:
    pids = find_tagged(tag)
    for pid in sorted(pids):
        _signal_pid(pid, signal.SIGTERM)
    deadline = time.monotonic() + max(0.0, grace)
    while time.monotonic() < deadline:
        pids |= find_tagged(tag)
        live = {pid for pid in pids if _is_live(pid)}
        if not live:
            return pids
        time.sleep(POLL_S)
    pids |= find_tagged(tag)
    for pid in sorted(pids):
        _signal_pid(pid, signal.SIGKILL)
    kill_deadline = time.monotonic() + 2.0
    while time.monotonic() < kill_deadline:
        if not {pid for pid in pids if _is_live(pid)}:
            break
        time.sleep(POLL_S)
    return pids


def _run_wrapper(seconds: float, grace: float, command: list[str]) -> int:
    tag = uuid.uuid4().hex
    env = os.environ.copy()
    env[TAG_ENV] = tag
    child: subprocess.Popen | None = None
    try:
        child = subprocess.Popen(command, env=env)
    except OSError:
        return 127
    stop = [None]

    def on_signal(signum, _frame):
        stop[0] = signum
        if child is not None and child.poll() is None:
            try:
                child.send_signal(signal.SIGTERM)
            except OSError:
                pass

    for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        try:
            signal.signal(signum, on_signal)
        except (ValueError, OSError):
            pass
    deadline = time.monotonic() + max(0.0, seconds)
    try:
        while True:
            rc = child.poll()
            if rc is not None:
                sweep_tag(tag, min(grace, 2.0))
                return rc if rc >= 0 else 128 + (-rc)
            if stop[0] is not None:
                try:
                    child.wait(timeout=max(0.1, min(grace, 2.0)))
                except subprocess.TimeoutExpired:
                    try:
                        child.kill()
                    except OSError:
                        pass
                sweep_tag(tag, grace)
                return 128 + int(stop[0])
            if time.monotonic() >= deadline:
                try:
                    child.send_signal(signal.SIGTERM)
                except OSError:
                    pass
                sweep_tag(tag, grace)
                if child.poll() is None:
                    try:
                        child.kill()
                    except OSError:
                        pass
                try:
                    child.wait(timeout=2.0)
                except subprocess.TimeoutExpired:
                    pass
                return 124
            time.sleep(POLL_S)
    finally:
        if child is not None and child.poll() is None:
            try:
                child.kill()
            except OSError:
                pass
            try:
                child.wait(timeout=1.0)
            except subprocess.TimeoutExpired:
                pass


def _run_sweeper(tag: str, seconds: float, parent_pid: int, grace: float) -> int:
    stop = [False]

    def on_signal(_signum, _frame):
        stop[0] = True

    for signum in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        try:
            signal.signal(signum, on_signal)
        except (ValueError, OSError):
            pass
    deadline = time.monotonic() + max(0.0, seconds)
    while time.monotonic() < deadline and not stop[0]:
        if parent_pid > 0 and os.getppid() != parent_pid:
            break
        time.sleep(POLL_S)
    sweep_tag(tag, grace)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seconds", required=True, type=float)
    parser.add_argument("--grace", type=float, default=DEFAULT_GRACE_S)
    parser.add_argument("--sweep-tag")
    parser.add_argument("--parent-pid", type=int, default=0)
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.seconds < 0:
        parser.error("--seconds must be non-negative")
    if args.grace < 0:
        parser.error("--grace must be non-negative")
    if args.sweep_tag:
        return _run_sweeper(args.sweep_tag, args.seconds, args.parent_pid, args.grace)
    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        parser.error("a command is required after --")
    return _run_wrapper(args.seconds, args.grace, command)


if __name__ == "__main__":
    raise SystemExit(main())
