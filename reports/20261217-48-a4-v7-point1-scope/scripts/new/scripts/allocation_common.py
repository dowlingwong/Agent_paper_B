#!/usr/bin/env python3
"""Shared host-local helpers for the §4A pair-hours watchdog and backstop.

Only the standard library and /proc are used here.  These helpers never read
the shared durable root; record copies to the root are done by a bounded child.
"""
from __future__ import annotations

import errno
import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path

TOKEN_ENV = "A4_ALLOCATION_TOKEN"
LOCAL_INTERPRETER = "/usr/bin/python3"


def token_digest(token: str) -> str:
    return hashlib.sha256(str(token).encode("utf-8")).hexdigest()


def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def local_interpreter_info(path: str = LOCAL_INTERPRETER) -> dict:
    path = str(path)
    if not os.path.isfile(path) or not os.access(path, os.X_OK):
        raise RuntimeError(f"local interpreter missing or not executable: {path}")
    return {"path": path, "real_path": os.path.realpath(path),
            "sha256": sha256_file(path)}


def verify_local_interpreter(state: dict) -> str:
    info = state.get("local_interpreter") if isinstance(state, dict) else None
    if not isinstance(info, dict):
        raise RuntimeError("local interpreter missing in local state")
    path = info.get("path")
    digest = info.get("sha256")
    if not isinstance(path, str) or not path or not isinstance(digest, str) or len(digest) != 64:
        raise RuntimeError("local interpreter record is incomplete in local state")
    if not os.path.isfile(path) or not os.access(path, os.X_OK):
        raise RuntimeError(f"local interpreter missing or not executable: {path}")
    if sha256_file(path) != digest:
        raise RuntimeError(f"local interpreter digest differs from local state: {path}")
    return path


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


def _gone_errno(exc: BaseException) -> bool:
    """True only when the kernel reports that the process is gone."""
    return isinstance(exc, (FileNotFoundError, ProcessLookupError)) or \
        getattr(exc, "errno", None) in (errno.ENOENT, errno.ESRCH)


def proc_stat(pid: int) -> dict:
    """Observe one process from /proc with a tri-state result.

    Returns {"status": "present", "info": {...}, "reason": None} for a live
    process, {"status": "absent", "info": None|..., "reason": code} only when
    the kernel says the process is gone (ENOENT/ESRCH, state Z or X) or the pid
    is invalid, and {"status": "unknown", "info": None, "reason": code} for
    every other failure (including an unreadable or malformed stat record).
    """
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return {"status": "unknown", "info": None, "reason": "invalid_pid"}
    if pid <= 0:
        return {"status": "absent", "info": None, "reason": "invalid_pid"}
    try:
        stat = Path(f"/proc/{pid}/stat").read_bytes()
    except OSError as exc:
        if _gone_errno(exc):
            return {"status": "absent", "info": None, "reason": "gone"}
        return {"status": "unknown", "info": None,
                "reason": "stat_error_" + type(exc).__name__}
    except Exception:
        return {"status": "unknown", "info": None, "reason": "stat_error"}
    try:
        rest = stat[stat.rindex(b")") + 2:].split()
        info = {
            "pid": pid,
            "state": rest[0].decode("ascii", "replace"),
            "ppid": int(rest[1]),
            "pgrp": int(rest[2]),
            "session": int(rest[3]),
            "start_ticks": int(rest[19]),
        }
    except Exception:
        return {"status": "unknown", "info": None, "reason": "stat_parse"}
    if info["state"] in ("Z", "X"):
        return {"status": "absent", "info": info, "reason": "dead_state"}
    return {"status": "present", "info": info, "reason": None}


def proc_state_start(pid) -> tuple[str | None, int | None]:
    res = proc_stat(pid)
    if res["status"] != "present":
        return res["status"], None
    info = res["info"]
    return info["state"], info["start_ticks"]


def proc_alive(pid, ticks=None) -> bool:
    """True unless the kernel proves the process is gone.

    Unknown observations are not absence: they return True so callers rescan
    and confirm termination instead of treating the process as gone.
    """
    res = proc_stat(pid)
    if res["status"] == "absent":
        return False
    if res["status"] == "unknown":
        return True
    info = res["info"]
    if ticks is not None:
        try:
            if info["start_ticks"] != int(ticks):
                return False
        except (TypeError, ValueError):
            return True
    return True


def proc_owner_matches(pid: int, uid: int) -> str:
    """Return 'present' if the owner matches, 'absent' if gone/another owner, else 'unknown'."""
    try:
        pid = int(pid)
        owner = os.stat(f"/proc/{pid}").st_uid
    except OSError as exc:
        if _gone_errno(exc):
            return "absent"
        return "unknown"
    except (TypeError, ValueError):
        return "unknown"
    try:
        want = int(uid)
    except (TypeError, ValueError):
        return "unknown"
    return "present" if owner == want else "absent"


def environ_has_token(pid: int, token: str) -> str:
    """Return 'present', 'absent' or 'unknown' for one process environment.

    A process is absent only when the kernel says it is gone (ENOENT/ESRCH or
    state Z/X) or a successful owner read shows another owner.  Every other
    failure of environ or metadata is unknown.
    """
    try:
        pid = int(pid)
    except (TypeError, ValueError):
        return "unknown"
    if pid <= 0:
        return "absent"
    try:
        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()
    except OSError as exc:
        if _gone_errno(exc):
            return "absent"
        st = proc_stat(pid)
        if st["status"] == "absent":
            return "absent"
        if st["status"] == "unknown":
            return "unknown"
        owner = proc_owner_matches(pid, os.getuid())
        if owner == "absent":
            return "absent"
        if owner == "unknown":
            return "unknown"
        try:
            env_owner = os.stat(f"/proc/{pid}/environ").st_uid
        except OSError as env_exc:
            if _gone_errno(env_exc):
                return "absent"
            return "unknown"
        if env_owner != os.getuid():
            return "absent"
        return "unknown"
    needle = (TOKEN_ENV + "=" + token).encode()
    return "present" if any(part == needle for part in raw.split(b"\0")) else "absent"


def token_processes(token: str, uid: int | None = None) -> dict:
    """Scan same-owner processes for the allocation token.

    Returns a tri-state scan dict: state is 'present', 'absent' or 'unknown',
    with the token procs, unknown own live pids (unreadable environ) and an
    error code for a failed /proc listing.  A failed listing or an unreadable
    own live environment is never reported as an empty/clean scan.
    """
    if not isinstance(token, str) or not token:
        return {"state": "absent", "procs": {}, "unknown": [], "error": None}
    if uid is None:
        uid = os.getuid()
    out: dict[int, dict] = {}
    unknown: list[dict] = []
    try:
        entries = list(Path("/proc").iterdir())
    except OSError as exc:
        return {"state": "unknown", "procs": {}, "unknown": [],
                "error": f"proc_listing_failed:{type(exc).__name__}"}
    for entry in entries:
        if not entry.name.isdigit():
            continue
        pid = int(entry.name)
        if pid == os.getpid():
            continue
        st = proc_stat(pid)
        if st["status"] == "absent":
            continue
        if st["status"] == "unknown":
            unknown.append({"pid": pid, "start_ticks": None, "state": None,
                            "ppid": None, "pgrp": None, "session": None,
                            "reason": str(st.get("reason") or "unknown")})
            continue
        info = st["info"]
        if info["state"] in ("Z", "X"):
            continue
        owner_state = proc_owner_matches(pid, uid)
        if owner_state == "absent":
            continue
        if owner_state == "unknown":
            unknown.append({"pid": pid, "start_ticks": info["start_ticks"],
                            "state": info["state"], "ppid": info["ppid"],
                            "pgrp": info["pgrp"], "session": info["session"],
                            "reason": "owner_unknown"})
            continue
        token_state = environ_has_token(pid, token)
        if token_state == "present":
            out[pid] = info
        elif token_state == "unknown":
            unknown.append({"pid": pid, "start_ticks": info["start_ticks"],
                            "state": info["state"], "ppid": info["ppid"],
                            "pgrp": info["pgrp"], "session": info["session"],
                            "reason": "environ_unreadable"})
    if unknown:
        state = "unknown"
    elif out:
        state = "present"
    else:
        state = "absent"
    return {"state": state, "procs": out, "unknown": unknown, "error": None}


def scan_is_clean(scan) -> bool:
    return isinstance(scan, dict) and scan.get("state") == "absent" \
        and not scan.get("procs") and not scan.get("unknown")


def scan_has_activity(scan) -> bool:
    if not isinstance(scan, dict):
        return True
    return bool(scan.get("procs")) or bool(scan.get("unknown")) or scan.get("state") != "absent"


_SCAN_CHILD = r"""
import json, os, sys
local_dir, token, uid = sys.argv[1], sys.argv[2], int(sys.argv[3])
if local_dir:
    sys.path.insert(0, local_dir)
import allocation_common as C
scan = C.token_processes(token, uid=uid)
print(json.dumps({"ok": True, "scan": scan}, sort_keys=True))
"""


def token_processes_bounded(token: str, uid: int | None = None, timeout: float = 5.0,
                            python_path: str | None = None) -> tuple[dict | None, str | None]:
    """Run the /procenviron token scan in a child with a strict wall-clock limit.

    Returns (scan, None) on success, where scan is the tri-state dict from
    token_processes, or (None, reason) if the child failed or the limit expired.
    A scan that does not return is never treated as empty.
    """
    if uid is None:
        uid = os.getuid()
    py = str(python_path or LOCAL_INTERPRETER)
    if not os.path.isfile(py) or not os.access(py, os.X_OK):
        return None, f"local interpreter missing: {py}"
    local_dir = str(Path(__file__).resolve().parent)
    try:
        proc = subprocess.Popen(
            [py, "-B", "-c", _SCAN_CHILD, local_dir, str(token), str(int(uid))],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            start_new_session=True,
        )
    except OSError as exc:
        return None, f"scan spawn failed: {type(exc).__name__}"
    try:
        out, _err = proc.communicate(timeout=max(0.05, float(timeout)))
    except subprocess.TimeoutExpired:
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
        return None, "scan_timeout"
    if proc.returncode != 0:
        return None, f"scan_rc_{proc.returncode}"
    try:
        doc = json.loads((out or "").strip().splitlines()[-1])
        if not isinstance(doc, dict) or doc.get("ok") is not True:
            return None, "scan_not_ok"
        raw_scan = doc.get("scan")
        if not isinstance(raw_scan, dict):
            return None, "scan_missing"
        state = raw_scan.get("state")
        if state not in ("present", "absent", "unknown"):
            return None, "scan_bad_state"
        out_procs = {}
        for key, value in (raw_scan.get("procs") or {}).items():
            if not isinstance(value, dict):
                continue
            try:
                pid = int(key)
                out_procs[pid] = {
                    "pid": pid, "state": value["state"], "ppid": int(value["ppid"]),
                    "pgrp": int(value["pgrp"]), "session": int(value["session"]),
                    "start_ticks": int(value["start_ticks"]),
                }
            except (KeyError, TypeError, ValueError):
                continue
        unknown = []
        for value in raw_scan.get("unknown") or []:
            if not isinstance(value, dict):
                continue
            try:
                pid = int(value["pid"])
            except (KeyError, TypeError, ValueError):
                continue

            def _opt_int(key):
                raw_value = value.get(key)
                if raw_value is None:
                    return None
                try:
                    return int(raw_value)
                except (TypeError, ValueError):
                    return None

            unknown.append({
                "pid": pid, "start_ticks": _opt_int("start_ticks"),
                "state": str(value.get("state") or ""),
                "ppid": _opt_int("ppid") or 0,
                "pgrp": _opt_int("pgrp") or 0,
                "session": _opt_int("session") or 0,
                "reason": str(value.get("reason") or "environ_unreadable"),
            })
        scan = {"state": state, "procs": out_procs, "unknown": unknown,
                "error": raw_scan.get("error")}
        return scan, None
    except Exception as exc:
        return None, f"scan_parse_{type(exc).__name__}"


def all_parent_map() -> dict[int, int]:
    parents: dict[int, int] = {}
    try:
        entries = list(Path("/proc").iterdir())
    except OSError:
        return parents
    for entry in entries:
        if not entry.name.isdigit():
            continue
        st = proc_stat(int(entry.name))
        if st["status"] == "present":
            parents[int(entry.name)] = int(st["info"]["ppid"])
    return parents


def classify_token_processes(token: str, state: dict, uid: int | None = None):
    """Return (job_procs, service_procs, scan) for token holders.

    A token process is a service process when it is a recorded service root or
    has a recorded service root as process group/session leader or ancestor.
    Everything else with the token is the job side.  scan carries the tri-state
    result and any unreadable own live processes (unknown).
    """
    scan = token_processes(token, uid=uid)
    procs = scan.get("procs") if isinstance(scan, dict) else {}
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
    return job, service, scan


def classify_unknown_links(scan, state: dict, known_procs: dict | None = None):
    """Link unknown own live pids to the allocation by recorded identity.

    Returns (linked, unlinked).  An unknown process is linked only when its
    pid/start ticks, parent, process group or session matches a recorded
    service/watchdog or a known allocation process.  Unlinked unknown processes
    are never signalled just because their environment was unreadable.
    """
    unknown = list((scan or {}).get("unknown") or []) if isinstance(scan, dict) else []
    if not unknown:
        return [], []
    roots: dict[int, int | None] = {}
    group_ids: set[int] = set()
    session_ids: set[int] = set()
    known_procs = known_procs or {}
    for pid, info in known_procs.items():
        try:
            ipid = int(pid)
        except (TypeError, ValueError):
            continue
        if not isinstance(info, dict):
            continue
        ticks = info.get("start_ticks")
        roots[ipid] = int(ticks) if type(ticks) is int else None
        for key, bucket in (("pgrp", group_ids), ("session", session_ids)):
            val = info.get(key)
            if type(val) is int and val > 0:
                bucket.add(val)
        group_ids.add(ipid)
        session_ids.add(ipid)
    for item in state.get("services") or []:
        if not isinstance(item, dict):
            continue
        pid, ticks = item.get("pid"), item.get("start_ticks")
        if type(pid) is int and pid > 0:
            roots.setdefault(pid, int(ticks) if type(ticks) is int else None)
            group_ids.add(pid)
            session_ids.add(pid)
    wd = state.get("watchdog") if isinstance(state.get("watchdog"), dict) else {}
    if wd:
        pid, ticks = wd.get("pid"), wd.get("start_ticks")
        if type(pid) is int and pid > 0:
            roots.setdefault(pid, int(ticks) if type(ticks) is int else None)
            group_ids.add(pid)
            session_ids.add(pid)
    roots_set = set(roots)

    def parent_linked(pid: int) -> bool:
        cur = pid
        for _ in range(16):
            st = proc_stat(cur)
            if st["status"] != "present":
                return False
            info = st["info"]
            ppid = int(info.get("ppid") or 0)
            if ppid in roots_set:
                rec_ticks = roots.get(ppid)
                pst = proc_stat(ppid)
                if rec_ticks is None or (pst["status"] == "present"
                                         and pst["info"]["start_ticks"] == rec_ticks):
                    return True
            if ppid <= 1 or ppid == cur:
                return False
            cur = ppid
        return False

    linked: list[dict] = []
    unlinked: list[dict] = []
    for item in unknown:
        if not isinstance(item, dict):
            continue
        try:
            pid = int(item.get("pid"))
        except (TypeError, ValueError):
            unlinked.append(item)
            continue
        ticks = item.get("start_ticks")
        is_linked = False
        if pid in roots:
            rec = roots[pid]
            if rec is None or ticks is None or int(ticks) == rec:
                is_linked = True
        if not is_linked:
            ppid = item.get("ppid")
            if type(ppid) is int and ppid in roots_set:
                rec = roots.get(ppid)
                pst = proc_stat(ppid)
                if rec is None or (pst["status"] == "present"
                                   and pst["info"]["start_ticks"] == rec):
                    is_linked = True
        if not is_linked and item.get("pgrp") in group_ids:
            is_linked = True
        if not is_linked and item.get("session") in session_ids:
            is_linked = True
        if not is_linked and parent_linked(pid):
            is_linked = True
        if is_linked:
            linked.append(item)
        else:
            unlinked.append(item)
    return linked, unlinked


def kill_pid(pid: int, sig: int, ticks=None) -> bool:
    """Signal only this uid's process if its start ticks still equal the record."""
    pid = int(pid)
    if pid <= 0 or pid == os.getpid():
        return False
    if proc_owner_matches(pid, os.getuid()) != "present":
        return False
    st = proc_stat(pid)
    if st["status"] != "present":
        return False
    info = st["info"]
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
    st = proc_stat(pid)
    if st["status"] != "present":
        return False
    info = st["info"]
    if proc_owner_matches(pid, os.getuid()) != "present":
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


def copy_files_bounded(tasks: list[dict], timeout: float, local_dir: Path,
                       python_path: str | None = None) -> dict:
    """Copy local records to the durable root in a child with a strict timeout.

    The parent never reads or writes the shared root.  A stalled child is killed
    after `timeout` seconds and cannot affect the kill sequence.  The child runs
    with the recorded system interpreter on local disk.
    """
    manifest = Path(local_dir) / ("copy-manifest-" + str(os.getpid()) + ".json")
    atomic_write_local(manifest, {"tasks": tasks})
    py = str(python_path or LOCAL_INTERPRETER)
    result = {"ok": False, "timeout": False, "copied": 0,
              "python": py, "python_real": os.path.realpath(py)}
    if not os.path.isfile(py) or not os.access(py, os.X_OK):
        result["error"] = f"local interpreter missing: {py}"
        return result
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
print(json.dumps({"ok": True, "copied": len(tasks),
                  "python_exe": sys.executable,
                  "python_real": os.path.realpath(sys.executable)}, sort_keys=True))
'''
    try:
        proc = subprocess.Popen(
            [py, "-B", "-c", child_code, str(manifest)],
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
