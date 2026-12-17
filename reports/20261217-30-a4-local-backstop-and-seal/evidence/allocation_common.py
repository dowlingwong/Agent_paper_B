#!/usr/bin/env python3
"""Shared host-local helpers for the §4A pair-hours watchdog and backstop.

Only the standard library and /proc are used here.  These helpers never read
the shared durable root; record copies to the root are done by a bounded child.
"""
from __future__ import annotations

import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

TOKEN_ENV = "A4_ALLOCATION_TOKEN"


def utc(epoch: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if epoch is None else epoch))


def atomic_write_local(path: Path, obj, mode: int = 0o600) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    tmp = path.with_name(path.name + ".tmp." + str(os.getpid()))
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)


def private_log(local_dir: Path, name: str, text: str) -> None:
    try:
        path = Path(local_dir) / name
        fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
        try:
            os.write(fd, text.encode("utf-8", "replace"))
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass


def proc_stat(pid: int) -> dict | None:
    try:
        pid = int(pid)
        if pid <= 0:
            return None
        stat = Path(f"/proc/{pid}/stat").read_text()
        rest = stat[stat.rindex(")") + 2:].split()
        return {
            "pid": pid,
            "state": rest[0],
            "ppid": int(rest[1]),
            "pgrp": int(rest[2]),
            "session": int(rest[3]),
            "start_ticks": int(rest[19]),
        }
    except Exception:
        return None


def proc_state_start(pid) -> tuple[str | None, int | None]:
    info = proc_stat(pid)
    if info is None:
        return None, None
    return info["state"], info["start_ticks"]


def proc_alive(pid, ticks=None) -> bool:
    info = proc_stat(pid)
    if info is None or info["state"] in ("Z", "X"):
        return False
    if ticks is not None and info["start_ticks"] != int(ticks):
        return False
    return True


def proc_owner_matches(pid: int, uid: int) -> bool:
    try:
        return os.stat(f"/proc/{int(pid)}").st_uid == int(uid)
    except OSError:
        return False


def environ_has_token(pid: int, token: str) -> bool:
    try:
        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()
    except OSError:
        return False
    needle = (TOKEN_ENV + "=" + token).encode()
    return any(part == needle for part in raw.split(b"\0"))


def token_processes(token: str, uid: int | None = None) -> dict[int, dict]:
    """All same-owner processes whose environ carries the allocation token."""
    if not isinstance(token, str) or not token:
        return {}
    if uid is None:
        uid = os.getuid()
    out: dict[int, dict] = {}
    try:
        entries = list(Path("/proc").iterdir())
    except OSError:
        return out
    for entry in entries:
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        if pid == os.getpid():
            continue
        info = proc_stat(pid)
        if info is None or info["state"] in ("Z", "X"):
            continue
        if not proc_owner_matches(pid, uid):
            continue
        if not environ_has_token(pid, token):
            continue
        out[pid] = info
    return out


def all_parent_map() -> dict[int, int]:
    parents: dict[int, int] = {}
    try:
        entries = list(Path("/proc").iterdir())
    except OSError:
        return parents
    for entry in entries:
        if not entry.name.isdigit():
            continue
        info = proc_stat(int(entry.name))
        if info is not None:
            parents[int(entry.name)] = int(info["ppid"])
    return parents


def classify_token_processes(token: str, state: dict, uid: int | None = None):
    """Return (job_procs, service_procs) for token holders.

    A token process is a service process when it is a recorded service root or
    has a recorded service root as process group/session leader or ancestor.
    Everything else with the token is the job side.
    """
    procs = token_processes(token, uid=uid)
    roots = set()
    record = {}
    for item in state.get("services") or []:
        if not isinstance(item, dict):
            continue
        pid = item.get("pid")
        ticks = item.get("start_ticks")
        if type(pid) is int and pid > 0:
            roots.add(pid)
            record[pid] = {"service": item.get("service"), "pid": pid,
                           "start_ticks": ticks, "record": item.get("start_record")}
    parents = all_parent_map()
    service: dict[int, dict] = {}
    job: dict[int, dict] = {}
    for pid, info in procs.items():
        is_service = False
        if pid in roots or info["pgrp"] in roots or info["session"] in roots:
            is_service = True
        else:
            cur = pid
            seen = set()
            while cur > 1 and cur not in seen:
                seen.add(cur)
                parent = parents.get(cur)
                if parent in roots:
                    is_service = True
                    break
                if not parent or parent == cur:
                    break
                cur = parent
        if is_service:
            service[pid] = info
        else:
            job[pid] = info
    return job, service


def kill_pid(pid: int, sig: int, ticks=None) -> bool:
    """Signal only this uid's process if its start ticks still equal the record."""
    pid = int(pid)
    if pid <= 0 or pid == os.getpid():
        return False
    if not proc_owner_matches(pid, os.getuid()):
        return False
    info = proc_stat(pid)
    if info is None or info["state"] in ("Z", "X"):
        return False
    if ticks is not None and info["start_ticks"] != int(ticks):
        return False
    try:
        os.kill(pid, sig)
        return True
    except OSError:
        return False


def kill_group(pid: int, sig: int, ticks=None) -> bool:
    """Signal the process group led by pid only after owner/ticks checks."""
    pid = int(pid)
    if pid <= 0 or pid == os.getpid():
        return False
    info = proc_stat(pid)
    if info is None or info["state"] in ("Z", "X"):
        return False
    if not proc_owner_matches(pid, os.getuid()):
        return False
    if ticks is not None and info["start_ticks"] != int(ticks):
        return False
    if info["pgrp"] != pid:
        return False
    try:
        os.killpg(pid, sig)
        return True
    except OSError:
        return False


def copy_files_bounded(tasks: list[dict], timeout: float, local_dir: Path) -> dict:
    """Copy local records to the durable root in a child with a strict timeout.

    The parent never reads or writes the shared root.  A stalled child is killed
    after `timeout` seconds and cannot affect the kill sequence.
    """
    manifest = Path(local_dir) / ("copy-manifest-" + str(os.getpid()) + ".json")
    atomic_write_local(manifest, {"tasks": tasks})
    child_code = r'''
import json, os, sys
tasks = json.load(open(sys.argv[1]))["tasks"]
for item in tasks:
    src, dst = item["src"], item["dst"]
    raw = open(src, "rb").read()
    parent = os.path.dirname(dst) or "."
    os.makedirs(parent, exist_ok=True, mode=0o700)
    tmp = dst + ".tmp." + str(os.getpid())
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, dst)
print(json.dumps({"ok": True, "copied": len(tasks)}, sort_keys=True))
'''
    result = {"ok": False, "timeout": False, "copied": 0}
    try:
        proc = subprocess.Popen(
            [sys.executable or "python3", "-B", "-c", child_code, str(manifest)],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=True,
        )
    except OSError as exc:
        result["error"] = f"{type(exc).__name__}: {exc}"
        return result
    try:
        out, err = proc.communicate(timeout=timeout)
        result["rc"] = proc.returncode
        private_log(Path(local_dir), "copy-records.log",
                    f"copy rc={proc.returncode} out={out!r} err={err[-2000:]!r}\n")
        if proc.returncode == 0:
            try:
                result.update(json.loads(out.strip().splitlines()[-1]))
            except Exception:
                result["ok"] = True
                result["copied"] = len(tasks)
    except subprocess.TimeoutExpired:
        result["timeout"] = True
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            try:
                proc.kill()
            except OSError:
                pass
        try:
            proc.communicate(timeout=2)
        except Exception:
            pass
        private_log(Path(local_dir), "copy-records.log",
                    f"copy timed out after {timeout}s; child killed\n")
    return result
