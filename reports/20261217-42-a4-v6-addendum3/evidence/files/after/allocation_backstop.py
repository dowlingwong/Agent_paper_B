#!/usr/bin/env python3
"""§4A host-local allocation backstop (compute/20261217-30, tier 2, no launch).

Runs in its own session before the services.  It never acts on a process without
the allocation token, and matches only same-owner processes whose start ticks
still agree with the observed record.  It kills the whole allocation:

  (a) 300 s before the end of the allocation if any token process is left, or
  (b) at once if the watchdog is dead or its local heartbeat is 30 s stale.

It also refuses to leave a frozen watchdog running after such a trigger.  If a
token process cannot be killed (for example state D), it records status
`survivors`, leaves the pair-hour intervals open and exits non-zero.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import signal
import socket
import sys
import threading
import time
from pathlib import Path

LOCAL_DIR = Path(__file__).resolve().parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))
import allocation_common as C  # noqa: E402


def _load_json(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def _write_root_record(root: Path, path: Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    tmp = path.with_name(path.name + ".tmp." + str(os.getpid()))
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    os.replace(tmp, path)
    dfd = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(dfd)
    finally:
        os.close(dfd)


def _heartbeat_epoch(path: Path) -> tuple[float | None, dict]:
    try:
        doc = _load_json(path)
        if isinstance(doc, dict) and isinstance(doc.get("epoch"), (int, float)):
            return float(doc["epoch"]), doc
    except Exception:
        pass
    try:
        return path.stat().st_mtime, {}
    except OSError:
        return None, {}


def _kill_all_token(token: str, uid: int, reason: str, wait_seconds: float,
                    private_log_dir: Path) -> tuple[bool, list[dict], list[dict]]:
    """Kill every token process, listing again until none or the time limit."""
    seen: dict[int, dict] = {}
    t0 = time.monotonic()
    while True:
        scan = C.token_processes(token, uid=uid)
        procs = (scan or {}).get("procs") or {}
        unknown = list((scan or {}).get("unknown") or [])
        for pid, info in procs.items():
            tracked = seen.setdefault(pid, {"pid": pid, "start_ticks": info["start_ticks"],
                                            "attempts": 0, "last_state": None})
            if tracked.get("start_ticks") != info["start_ticks"]:
                tracked["start_ticks"] = info["start_ticks"]
            tracked["attempts"] += 1
            tracked["last_state"] = info["state"]
            C.kill_pid(pid, signal.SIGKILL, info["start_ticks"])
        if C.scan_is_clean(scan):
            return True, [], list(seen.values())
        if time.monotonic() - t0 >= wait_seconds:
            remaining = [{"pid": pid, "start_ticks": info["start_ticks"],
                          "state": info["state"]}
                         for pid, info in sorted(procs.items())]
            remaining.extend(unknown)
            if not remaining:
                remaining = [{"pid": None, "state": "unknown",
                              "scan_error": str((scan or {}).get("error") or "scan_unknown")}]
            C.private_log(private_log_dir, "backstop.log",
                          f"{C.utc()} survivors reason={reason} {remaining}\n")
            return False, remaining, list(seen.values())
        time.sleep(0.1)


def _stop_records_local(state: dict, local_dir: Path, host: str,
                        stopped_utc: str, include_watchdog: bool,
                        include_backstop: bool, backstop_pid: int,
                        backstop_ticks: int) -> tuple[list[dict], list[dict]]:
    """Write stop records locally; return (root copy tasks, local record docs)."""
    record_dir = Path(local_dir) / "service-records"
    record_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    root = Path(str(state.get("root")))
    root_dir = root / "service-records"
    stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    tasks: list[dict] = []
    docs: list[dict] = []

    def already_local(service: str, pid: int) -> bool:
        for path in record_dir.glob(f"service-stop-{service}-{pid}-*.json"):
            try:
                doc = json.loads(path.read_text())
                if doc.get("service") == service and doc.get("pid") == pid:
                    return True
            except Exception:
                continue
        return False

    def add(service: str, pid: int, ticks: int, reason: str, signalled: bool,
            forced: bool, root_present: bool = True) -> None:
        if not service or type(pid) is not int or type(ticks) is not int:
            return
        if already_local(service, pid):
            return
        doc = {
            "schema": "paperb_a4_service_record/v1", "event": "stop",
            "service": service, "stopped_utc": stopped_utc,
            "pid": pid, "start_ticks": ticks, "host": host,
            "signalled": bool(signalled), "forced_kill": bool(forced),
            "reason": reason,
        }
        name = f"service-stop-{service}-{pid}-{stamp}.json"
        C.atomic_write_local(record_dir / name, doc)
        docs.append(doc)
        tasks.append({"src": str(record_dir / name),
                      "dst": str(root_dir / name)})

    for item in state.get("services") or []:
        if not isinstance(item, dict):
            continue
        add(str(item.get("service") or ""), item.get("pid"), item.get("start_ticks"),
            "backstop_trigger", True, True)
    wd = state.get("watchdog") if isinstance(state.get("watchdog"), dict) else {}
    if include_watchdog and wd:
        add("watchdog", wd.get("pid"), wd.get("start_ticks"),
            "backstop_trigger", True, True)
    if include_backstop:
        add("backstop", backstop_pid, backstop_ticks,
            "backstop_trigger", False, False)
    return tasks, docs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=None)
    ap.add_argument("--local-dir", type=Path, default=None)
    ap.add_argument("--state", type=Path, default=None)
    ap.add_argument("--ready-fd", type=int, default=None)
    args = ap.parse_args(argv)
    local_dir = (args.local_dir or LOCAL_DIR).resolve()
    state_path = (args.state or (local_dir / "allocation.json")).resolve()
    try:
        state = _load_json(state_path)
    except Exception as exc:
        _fail_ready(args.ready_fd, f"local allocation state unavailable: {type(exc).__name__}")
        return 2
    root = Path(str(state.get("root") or (args.root if args.root else ""))).resolve()
    if not str(root) or str(root) == ".":
        _fail_ready(args.ready_fd, "root is missing in local state")
        return 2
    if args.root is not None and Path(args.root).resolve() != root:
        _fail_ready(args.ready_fd, "backstop root differs from local state")
        return 2
    token = str(state.get("token") or "")
    if len(token) < 32:
        _fail_ready(args.ready_fd, "allocation token missing or too short in local state")
        return 2
    try:
        local_py = C.verify_local_interpreter(state)
    except Exception as exc:
        _fail_ready(args.ready_fd, f"local interpreter unavailable: {type(exc).__name__}")
        return 2
    token_sha256 = C.token_digest(token)
    host = str(state.get("host") or socket.gethostname())
    if host != socket.gethostname():
        _fail_ready(args.ready_fd, "local state host differs from this host")
        return 2
    try:
        uid = int(state.get("uid", os.getuid()))
        allocation_end_epoch = float(state["allocation_end_epoch"])
        deadline_epoch = float(state["deadline_epoch"])
    except Exception as exc:
        _fail_ready(args.ready_fd, f"local allocation timing invalid: {type(exc).__name__}")
        return 2
    try:
        margin_seconds = float(state.get("margin_seconds", 600.0))
    except (TypeError, ValueError):
        margin_seconds = 600.0
    stale_seconds = float(os.environ.get("A4_BACKSTOP_STALE_SECONDS", "30"))
    reserve_seconds = float(os.environ.get("A4_BACKSTOP_RESERVE_SECONDS", "300"))
    poll_seconds = float(os.environ.get("A4_BACKSTOP_POLL_SECONDS", "0.5"))
    copy_timeout = float(os.environ.get("A4_BACKSTOP_COPY_TIMEOUT_SECONDS", "10"))
    kill_wait = float(os.environ.get("A4_BACKSTOP_KILL_WAIT_SECONDS", "10"))
    scan_timeout = float(os.environ.get("A4_BACKSTOP_SCAN_TIMEOUT_SECONDS", "5"))
    refresh_seconds = float(os.environ.get("A4_BACKSTOP_REFRESH_SECONDS", "5"))
    for value, name in ((stale_seconds, "stale_seconds"), (reserve_seconds, "reserve_seconds"),
                        (poll_seconds, "poll_seconds"), (copy_timeout, "copy_timeout"),
                        (kill_wait, "kill_wait"), (scan_timeout, "scan_timeout"),
                        (refresh_seconds, "refresh_seconds")):
        if not math.isfinite(value) or value < 0:
            _fail_ready(args.ready_fd, f"backstop {name} invalid")
            return 2
    if poll_seconds <= 0:
        poll_seconds = 0.5
    if scan_timeout <= 0:
        _fail_ready(args.ready_fd, "backstop scan_timeout invalid")
        return 2
    if refresh_seconds <= 0:
        refresh_seconds = 5.0
    # The default reserve (300 s) lies inside the 600 s reserve margin and is
    # therefore 300 s after the watchdog deadline (= 300 s before the end of
    # the allocation).  For short test allocations where the nominal reserve is
    # longer than the whole margin, do not trigger before the allocation end.
    if reserve_seconds < margin_seconds:
        reserve_trigger_epoch = allocation_end_epoch - reserve_seconds
    else:
        reserve_trigger_epoch = allocation_end_epoch
    own = C.proc_stat(os.getpid())
    info = own["info"] if own["status"] == "present" else None
    if info is None or info.get("start_ticks") is None:
        _fail_ready(args.ready_fd, "backstop cannot read its own /proc start ticks")
        return 2
    ticks = int(info["start_ticks"])
    record_name = f"service-start-backstop-{os.getpid()}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json"
    record_path = root / "service-records" / record_name
    start_doc = {
        "schema": "paperb_a4_service_record/v1", "event": "start",
        "service": "backstop", "started_utc": C.utc(),
        "pid": os.getpid(), "start_ticks": ticks, "host": host,
        "allocation_end_utc": C.utc(allocation_end_epoch),
        "deadline_utc": C.utc(deadline_epoch),
        "allocation_token_sha256": token_sha256,
        "local_interpreter": state.get("local_interpreter"),
    }
    try:
        _write_root_record(root, record_path, start_doc)
        local_records = local_dir / "service-records"
        local_records.mkdir(parents=True, exist_ok=True, mode=0o700)
        C.atomic_write_local(local_records / record_name, start_doc)
    except Exception as exc:
        _fail_ready(args.ready_fd, f"cannot write backstop start record: {type(exc).__name__}")
        return 2
    ready = {"ok": True, "pid": os.getpid(), "start_ticks": ticks,
             "record": str(record_path), "started_utc": start_doc["started_utc"],
             "allocation_end_epoch": allocation_end_epoch, "deadline_epoch": deadline_epoch,
             "stale_seconds": stale_seconds, "reserve_seconds": reserve_seconds,
             "host": host, "local_dir": str(local_dir)}
    if args.ready_fd is not None:
        try:
            os.write(args.ready_fd, (json.dumps(ready, sort_keys=True) + "\n").encode())
            os.close(args.ready_fd)
        except OSError:
            pass

    known: dict[int, dict] = {}
    known_lock = threading.Lock()

    def _set_known(procs: dict[int, dict]) -> None:
        with known_lock:
            known.clear()
            known.update({int(pid): dict(info) for pid, info in procs.items()})

    def _snapshot_known() -> dict[int, dict]:
        with known_lock:
            return {int(pid): dict(info) for pid, info in known.items()}

    def _merge_recorded(state_doc: dict) -> None:
        snap = _snapshot_known()
        for item in state_doc.get("services") or []:
            if not isinstance(item, dict):
                continue
            pid, ticks = item.get("pid"), item.get("start_ticks")
            if type(pid) is not int or pid <= 0:
                continue
            cur_res = C.proc_stat(pid)
            cur = cur_res["info"] if cur_res["status"] == "present" else None
            if cur is not None and (ticks is None or cur["start_ticks"] == ticks):
                snap[pid] = cur
        wd = state_doc.get("watchdog") if isinstance(state_doc.get("watchdog"), dict) else {}
        wd_pid, wd_ticks = wd.get("pid"), wd.get("start_ticks")
        if type(wd_pid) is int and wd_pid > 0:
            cur_res = C.proc_stat(wd_pid)
            cur = cur_res["info"] if cur_res["status"] == "present" else None
            if cur is not None and (wd_ticks is None or cur["start_ticks"] == wd_ticks):
                snap[wd_pid] = cur
        _set_known(snap)

    _merge_recorded(state)
    initial_scan, _initial_err = C.token_processes_bounded(token, uid, scan_timeout, local_py)
    if isinstance(initial_scan, dict):
        merged = _snapshot_known()
        merged.update(initial_scan.get("procs") or {})
        _set_known(merged)

    refresh_stop = threading.Event()

    def _refresh_loop() -> None:
        while not refresh_stop.is_set():
            scan, err = C.token_processes_bounded(token, uid, scan_timeout, local_py)
            if isinstance(scan, dict):
                procs = scan.get("procs") or {}
                with known_lock:
                    alive = {}
                    for pid, info in procs.items():
                        if pid == os.getpid():
                            continue
                        alive[pid] = dict(info)
                    # Recorded services and watchdog stay known even if a scan
                    # returns just before or after they appear.
                    for pid, info in list(known.items()):
                        cur_res = C.proc_stat(pid)
                        if cur_res["status"] == "present" and \
                                cur_res["info"]["start_ticks"] == info.get("start_ticks"):
                            alive.setdefault(pid, cur_res["info"])
                        elif cur_res["status"] == "unknown":
                            alive.setdefault(pid, dict(info))
                    known.clear()
                    known.update(alive)
            refresh_stop.wait(refresh_seconds)

    threading.Thread(target=_refresh_loop, name="backstop-refresh", daemon=True).start()

    def _alive_known() -> list[dict]:
        out = []
        for pid, info in _snapshot_known().items():
            if pid == os.getpid():
                continue
            cur_res = C.proc_stat(pid)
            if cur_res["status"] == "present" and \
                    cur_res["info"]["start_ticks"] == info.get("start_ticks"):
                out.append({"pid": pid, "start_ticks": cur_res["info"]["start_ticks"],
                            "state": cur_res["info"]["state"]})
            elif cur_res["status"] == "unknown":
                out.append({"pid": pid, "start_ticks": info.get("start_ticks"),
                            "state": "unknown", "reason": cur_res.get("reason"),
                            "unknown_metadata": True})
        return out

    def _kill_known_first(state_doc: dict, reason: str) -> tuple[dict[int, dict], bool]:
        """Kill recorded services (and groups) and every listed process, stat only."""
        targets = _snapshot_known()
        service_pids = set()
        for item in state_doc.get("services") or []:
            if not isinstance(item, dict):
                continue
            pid, ticks = item.get("pid"), item.get("start_ticks")
            if type(pid) is not int or pid <= 0:
                continue
            service_pids.add(pid)
            cur_res = C.proc_stat(pid)
            cur = cur_res["info"] if cur_res["status"] == "present" else None
            if cur is not None and (ticks is None or cur["start_ticks"] == ticks):
                targets[pid] = cur
        wd = state_doc.get("watchdog") if isinstance(state_doc.get("watchdog"), dict) else {}
        wd_pid, wd_ticks = wd.get("pid"), wd.get("start_ticks")
        watchdog_killed = False
        seen: dict[int, dict] = {}
        for pid, info in sorted(targets.items()):
            if pid == os.getpid():
                continue
            ticks = info.get("start_ticks")
            cur_res = C.proc_stat(pid)
            if cur_res["status"] != "present":
                continue
            cur = cur_res["info"]
            if cur["start_ticks"] != ticks:
                continue
            seen[pid] = {"pid": pid, "start_ticks": ticks, "state": cur["state"],
                         "pgrp": cur["pgrp"], "session": cur["session"], "attempts": 1,
                         "last_state": cur["state"]}
            if pid in service_pids or cur["pgrp"] == pid:
                C.kill_group(pid, signal.SIGKILL, ticks)
            if C.kill_pid(pid, signal.SIGKILL, ticks) and type(wd_pid) is int and pid == wd_pid:
                watchdog_killed = True
        deadline = time.monotonic() + min(max(0.1, kill_wait), 2.0)
        while time.monotonic() < deadline:
            alive = False
            for pid, info in list(targets.items()):
                if pid == os.getpid():
                    continue
                ticks = info.get("start_ticks")
                cur_res = C.proc_stat(pid)
                if cur_res["status"] == "unknown":
                    alive = True
                    rec = seen.setdefault(pid, {"pid": pid, "start_ticks": ticks,
                                                "pgrp": None, "session": None,
                                                "attempts": 0, "last_state": "unknown"})
                    rec["attempts"] += 1
                    rec["last_state"] = "unknown"
                    continue
                if cur_res["status"] != "present":
                    continue
                cur = cur_res["info"]
                if cur["start_ticks"] == ticks:
                    alive = True
                    rec = seen.setdefault(pid, {"pid": pid, "start_ticks": ticks,
                                                "pgrp": cur["pgrp"], "session": cur["session"],
                                                "attempts": 0, "last_state": cur["state"]})
                    rec["attempts"] += 1
                    rec["last_state"] = cur["state"]
                    if pid in service_pids or cur["pgrp"] == pid:
                        C.kill_group(pid, signal.SIGKILL, ticks)
                    if C.kill_pid(pid, signal.SIGKILL, ticks) and type(wd_pid) is int and pid == wd_pid:
                        watchdog_killed = True
            if not alive:
                break
            time.sleep(0.05)
        return seen, watchdog_killed

    def _scan_until_gone(reason: str, seen: dict[int, dict]) -> tuple[bool, list[dict], list[dict], list[dict]]:
        """Bounded scan after the known kills.

        A failed listing or unresolved unknown own live process is never a
        clean end: scan again within the reserve, then record STOP/survivors.
        Unknown processes are killed only after linking them to the allocation
        by recorded pid/ticks, parent, group or session.
        """
        deadline = time.monotonic() + max(0.1, kill_wait)
        unknown_remaining: list[dict] = []
        while True:
            scan, err = C.token_processes_bounded(token, uid, scan_timeout, local_py)
            now = time.monotonic()
            if not isinstance(scan, dict):
                unknown_remaining = _alive_known() + [{
                    "scan_error": str(err), "pid": None, "state": "unknown",
                    "reason": "scan_failed"}]
                if now >= deadline:
                    return False, unknown_remaining, list(seen.values()), unknown_remaining
                time.sleep(0.1)
                continue
            procs = scan.get("procs") or {}
            linked_known = dict(_snapshot_known())
            for pid, info in seen.items():
                if isinstance(info, dict):
                    linked_known.setdefault(pid, info)
            linked_known.update(procs)
            # Kill present token processes first.
            for pid, info in procs.items():
                if pid == os.getpid():
                    continue
                rec = seen.setdefault(pid, {"pid": pid, "start_ticks": info.get("start_ticks"),
                                            "pgrp": info.get("pgrp"), "session": info.get("session"),
                                            "attempts": 0, "last_state": info.get("state")})
                rec["attempts"] += 1
                rec["last_state"] = info.get("state")
                if info.get("pgrp") == pid:
                    C.kill_group(pid, signal.SIGKILL, info.get("start_ticks"))
                C.kill_pid(pid, signal.SIGKILL, info.get("start_ticks"))
            # Link unknown own live pids to the allocation before any kill.
            linked_unknown, unlinked_unknown = C.classify_unknown_links(
                scan, state, linked_known)
            for item in linked_unknown:
                pid = item.get("pid")
                ticks = item.get("start_ticks")
                if type(pid) is not int:
                    continue
                rec = seen.setdefault(pid, {"pid": pid, "start_ticks": ticks,
                                            "pgrp": item.get("pgrp"), "session": item.get("session"),
                                            "attempts": 0, "last_state": item.get("state"),
                                            "unknown_linked": True})
                rec["attempts"] += 1
                C.kill_pid(pid, signal.SIGKILL, ticks)
            alive = _alive_known()
            for pid, info in procs.items():
                cur_res = C.proc_stat(pid)
                if cur_res["status"] == "unknown":
                    alive.append({"pid": pid, "start_ticks": info.get("start_ticks"),
                                  "state": "unknown", "reason": cur_res.get("reason"),
                                  "unknown_metadata": True})
                    continue
                if cur_res["status"] != "present":
                    continue
                cur = cur_res["info"]
                if cur["start_ticks"] == info.get("start_ticks"):
                    alive.append({"pid": pid, "start_ticks": cur["start_ticks"], "state": cur["state"]})
                    C.kill_pid(pid, signal.SIGKILL, cur["start_ticks"])
            for item in linked_unknown:
                pid = item.get("pid")
                if type(pid) is not int:
                    continue
                cur_res = C.proc_stat(pid)
                if cur_res["status"] == "unknown":
                    alive.append({"pid": pid, "start_ticks": item.get("start_ticks"),
                                  "state": "unknown", "unknown_linked": True,
                                  "reason": cur_res.get("reason")})
                    continue
                if cur_res["status"] != "present":
                    continue
                cur = cur_res["info"]
                if item.get("start_ticks") is None or cur["start_ticks"] == item.get("start_ticks"):
                    alive.append({"pid": pid, "start_ticks": cur["start_ticks"], "state": cur["state"],
                                  "unknown_linked": True})
                    C.kill_pid(pid, signal.SIGKILL, item.get("start_ticks"))
            uniq = {}
            for item in alive:
                key = item.get("pid")
                if key is not None:
                    uniq[key] = item
            alive = list(uniq.values())
            unknown_remaining = list(unlinked_unknown)
            if C.scan_is_clean(scan) and not alive:
                return True, [], list(seen.values()), []
            unresolved = bool(alive) or bool(unknown_remaining)
            if not unresolved and scan.get("state") == "unknown":
                unknown_remaining = [{"pid": None, "state": "unknown",
                                      "scan_error": str(scan.get("error") or "scan_unknown"),
                                      "reason": "scan_unknown"}]
                unresolved = True
            if not unresolved:
                return True, [], list(seen.values()), []
            if now >= deadline:
                remaining = list(alive) + list(unknown_remaining)
                if remaining:
                    C.private_log(local_dir, "backstop.log",
                                  f"{C.utc()} survivors reason={reason} {remaining}\n")
                return False, remaining, list(seen.values()), unknown_remaining
            time.sleep(0.1)

    stop = {"requested": False}

    def handler(signum, frame):
        stop["requested"] = True

    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, handler)

    last_state = state
    while not stop["requested"]:
        try:
            fresh = _load_json(state_path)
            if fresh.get("token") == token and str(fresh.get("root")) == str(root):
                last_state = fresh
                state = fresh
        except Exception:
            pass
        _merge_recorded(state)
        heartbeat_path = Path(str(state.get("heartbeat_path") or
                                  (local_dir / "watchdog-heartbeat.json")))
        done_path = local_dir / "watchdog-done.json"
        wd = state.get("watchdog") if isinstance(state.get("watchdog"), dict) else {}
        wd_pid = wd.get("pid")
        wd_ticks = wd.get("start_ticks")
        now = time.time()
        reason = None
        done_doc = None
        if done_path.is_file():
            try:
                done_doc = _load_json(done_path)
            except Exception:
                done_doc = {"status": "unknown"}
            scan, scan_err = C.token_processes_bounded(token, uid, scan_timeout, local_py)
            known_alive = _alive_known()
            if isinstance(scan, dict) and C.scan_is_clean(scan) and not known_alive:
                # Normal watchdog completion: close our own start record and exit.
                tasks, _docs = _stop_records_local(
                    state, local_dir, host, C.utc(),
                    include_watchdog=False, include_backstop=True,
                    backstop_pid=os.getpid(), backstop_ticks=ticks)
                C.copy_files_bounded(tasks, copy_timeout, local_dir, local_py)
                refresh_stop.set()
                C.atomic_write_local(local_dir / "backstop-done.json", {
                    "schema": "paperb_a4_backstop_done/v1", "pid": os.getpid(),
                    "start_ticks": ticks, "done_utc": C.utc(),
                    "status": "watchdog_done", "trigger": "watchdog_done",
                })
                return 0
            reason = "watchdog_done_with_processes"
        else:
            alive = False
            if type(wd_pid) is int and type(wd_ticks) is int:
                alive = C.proc_alive(wd_pid, wd_ticks)
            hb_epoch, _hb = _heartbeat_epoch(heartbeat_path)
            stale = hb_epoch is None or (now - hb_epoch) > stale_seconds
            if not alive:
                reason = "watchdog_lost"
            elif stale:
                reason = "watchdog_heartbeat_stale"
            elif now >= reserve_trigger_epoch:
                scan, scan_err = C.token_processes_bounded(token, uid, scan_timeout, local_py)
                if _alive_known() or not isinstance(scan, dict) or C.scan_has_activity(scan):
                    reason = "reserve_300s"
        if reason is not None:
            triggered_utc = C.utc(now)
            C.private_log(local_dir, "backstop.log",
                          f"{triggered_utc} trigger reason={reason} token={token[:8]}...\n")
            # Kill recorded services/groups and every known listed process first,
            # using /proc/<pid>/stat only; scan (/proc/*/environ) only afterwards.
            seen_map, watchdog_killed = _kill_known_first(state, reason)
            ok, remaining, seen, unknown_remaining = _scan_until_gone(reason, seen_map)
            if type(wd_pid) is int and type(wd_ticks) is int and wd_pid != os.getpid():
                if C.proc_alive(wd_pid, wd_ticks):
                    if C.kill_pid(wd_pid, signal.SIGKILL, wd_ticks):
                        watchdog_killed = True
            stopped_utc = C.utc()
            status = "survivors" if (not ok or remaining or unknown_remaining) else "limit_enforced"
            report: dict = {
                "schema": "paperb_a4_pair_hours_limit/v1",
                "task": "compute/20261217-39",
                "status": status,
                "triggered_by": "backstop",
                "trigger": reason,
                "triggered_utc": triggered_utc,
                "stopped_utc": stopped_utc,
                "allocation_end_utc": C.utc(allocation_end_epoch),
                "deadline_utc": C.utc(deadline_epoch),
                "stale_seconds": stale_seconds,
                "reserve_seconds": reserve_seconds,
                "backstop_pid": os.getpid(),
                "backstop_start_ticks": ticks,
                "watchdog_pid": wd_pid,
                "watchdog_start_ticks": wd_ticks,
                "watchdog_killed_by_backstop": watchdog_killed,
                "token_processes_seen": seen,
                "survivors": remaining,
                "unknown_processes": unknown_remaining,
                "local_dir": str(local_dir),
            }
            tasks: list[dict] = []
            if status == "limit_enforced":
                stop_tasks, stop_docs = _stop_records_local(
                    state, local_dir, host, stopped_utc,
                    include_watchdog=True, include_backstop=True,
                    backstop_pid=os.getpid(), backstop_ticks=ticks)
                report["stop_records_written"] = len(stop_docs)
                tasks.extend(stop_tasks)
            local_limit = local_dir / "pair-hours-limit.json"
            # If the watchdog already recorded a local limit, do not overwrite it
            # unless this backstop trigger adds survivor information.
            if status == "survivors" or not local_limit.is_file():
                C.atomic_write_local(local_limit, report)
            tasks.insert(0, {"src": str(local_limit),
                             "dst": str(root / "pair-hours-limit.json")})
            copy_result = C.copy_files_bounded(tasks, copy_timeout, local_dir, local_py)
            report_for_local = dict(report)
            report_for_local["root_copy"] = copy_result
            C.atomic_write_local(local_limit, report_for_local)
            C.atomic_write_local(local_dir / "backstop-done.json", {
                "schema": "paperb_a4_backstop_done/v1", "pid": os.getpid(),
                "start_ticks": ticks, "done_utc": stopped_utc, "status": status,
                "trigger": reason,
            })
            refresh_stop.set()
            return 0 if status == "limit_enforced" else 1
        time.sleep(min(poll_seconds, max(0.05, allocation_end_epoch - now + 1.0)))
    return 0


def _fail_ready(fd, message: str) -> None:
    if fd is None:
        return
    try:
        os.write(fd, (json.dumps({"ok": False, "error": message}) + "\n").encode())
        os.close(fd)
    except OSError:
        pass


if __name__ == "__main__":
    raise SystemExit(main())
