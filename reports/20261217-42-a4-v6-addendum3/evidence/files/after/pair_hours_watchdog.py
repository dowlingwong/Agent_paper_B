#!/usr/bin/env python3
"""§4A pair-hours watchdog, host-local (compute/20261217-30, tier 2, no launch).

Started before the two services from a private copy on local disk.  At its
deadline it reads only local state and /proc: the job is ended first (TERM, then
KILL), then the services (TERM, then their process groups are KILLed directly,
never through stop_services.sh).  Records are written locally first; a bounded
child copies them to the durable root after the kills.  A separate backstop
watches this process from the same local directory.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import socket
import sys
import time
from pathlib import Path

LOCAL_DIR = Path(__file__).resolve().parent
if str(LOCAL_DIR) not in sys.path:
    sys.path.insert(0, str(LOCAL_DIR))
import allocation_common as C  # noqa: E402


def _load_json(path: Path) -> dict:
    return json.loads(Path(path).read_text())


def _root_write_record(root: Path, path: Path, obj: dict) -> None:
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


def _beat(path: Path, pid: int, ticks: int, deadline_epoch: float,
          context: dict) -> float:
    now = time.time()
    state = dict(context)
    state.update({"epoch": now, "utc": C.utc(now), "pid": pid,
                  "start_ticks": ticks, "deadline_epoch": deadline_epoch})
    try:
        C.atomic_write_local(path, state)
    except OSError:
        pass
    return now


def _alive_any(procs: dict[int, dict]) -> list[dict]:
    out = []
    for pid, info in procs.items():
        if C.proc_alive(pid, info.get("start_ticks")):
            out.append({"pid": pid, "start_ticks": info.get("start_ticks")})
    return sorted(out, key=lambda x: x["pid"])


def _scan_job_service(state: dict) -> tuple[dict[int, dict], dict[int, dict], dict]:
    token = str(state.get("token") or "")
    uid = int(state.get("uid", os.getuid()))
    job, service, scan = C.classify_token_processes(token, state, uid=uid)
    return job, service, scan


def _job_env_wrapper_pid(job: dict[int, dict]) -> int | None:
    for pid in sorted(job):
        try:
            raw = Path(f"/proc/{pid}/environ").read_bytes()
        except OSError:
            continue
        parts = raw.split(b"\0")
        if any(p.startswith(b"PAPERB_A4_LEASE_RUNNING_RECORD=") for p in parts):
            return pid
    return None


def _job_env_job_id(job: dict[int, dict]) -> str | None:
    for pid in sorted(job):
        try:
            raw = Path(f"/proc/{pid}/environ").read_bytes()
        except OSError:
            continue
        for part in raw.split(b"\0"):
            if part.startswith(b"PAPERB_A4_LEASE_JOB_ID="):
                try:
                    return part.split(b"=", 1)[1].decode("utf-8", "replace")
                except Exception:
                    pass
    return None


def _state_get(state: dict, key: str, default):
    cfg = state.get("config") if isinstance(state.get("config"), dict) else {}
    if key in state:
        return state[key]
    return cfg.get(key, default)


def _stop_job(state: dict, report: dict, beat, local_dir: Path,
              job_grace: float, job_kill_wait: float) -> None:
    job0, _service0, scan0 = _scan_job_service(state)
    entry: dict = {"actions": [], "descendants_at_start": []}
    if not job0 and not (isinstance(scan0, dict) and scan0.get("unknown")):
        report["running_jobs"] = []
        return
    if isinstance(scan0, dict) and scan0.get("unknown"):
        entry["scan_unknown_at_start"] = list(scan0.get("unknown") or [])
    if not job0:
        entry["note"] = "token scan unknown; no readable job process identified"
        report["running_jobs"] = [entry]
        report["_job_remaining_count"] = len((scan0 or {}).get("unknown") or []) or 1
        return
    wrapper_pid = _job_env_wrapper_pid(job0)
    if wrapper_pid is None:
        wrapper_pid = sorted(job0)[0]
    wrapper_ticks = job0[wrapper_pid]["start_ticks"]
    entry.update({
        "lease_wrapper_pid": wrapper_pid,
        "lease_wrapper_start_ticks": wrapper_ticks,
        "job_id": _job_env_job_id(job0),
        "descendants_at_start": [
            {"pid": pid, "start_ticks": info["start_ticks"]}
            for pid, info in sorted(job0.items()) if pid != wrapper_pid
        ],
        "guardian_end_present": False,
    })
    actions = entry["actions"]

    def mark_term(pid: int, ticks: int, is_wrapper: bool) -> None:
        if not C.proc_alive(pid, ticks):
            actions.append("wrapper_gone_before_TERM" if is_wrapper else
                           f"descendant_gone_before_TERM:{pid}")
            return
        ok = C.kill_pid(pid, signal.SIGTERM, ticks)
        if is_wrapper:
            actions.append("TERM_wrapper" if ok else "TERM_wrapper_failed")
        else:
            actions.append(f"TERM_descendant:{pid}" if ok else f"TERM_descendant_failed:{pid}")

    mark_term(wrapper_pid, wrapper_ticks, True)
    for pid, info in sorted(job0.items()):
        if pid != wrapper_pid:
            mark_term(pid, info["start_ticks"], False)

    term_deadline = time.monotonic() + max(0.0, job_grace)
    last_beat = 0.0
    while True:
        now_mono = time.monotonic()
        if now_mono - last_beat >= 0.5:
            beat()
            last_beat = now_mono
        job_now, _svc_now, scan_now = _scan_job_service(state)
        # Include any token process that was not classified as a service.
        if not job_now and not (isinstance(scan_now, dict) and scan_now.get('unknown')):
            break
        if now_mono >= term_deadline:
            break
        time.sleep(min(0.2, max(0.0, term_deadline - now_mono)))

    # Rescan immediately before KILL so descendants created during TERM are included.
    job_after, _svc_after, scan_after = _scan_job_service(state)
    if wrapper_pid in job_after:
        wrapper_ticks = job_after[wrapper_pid]["start_ticks"] or wrapper_ticks
    for pid, info in sorted(job_after.items()):
        ticks = info["start_ticks"]
        if not C.proc_alive(pid, ticks):
            continue
        ok = C.kill_pid(pid, signal.SIGKILL, ticks)
        if pid == wrapper_pid:
            actions.append("KILL_wrapper_after_grace" if ok else "KILL_wrapper_failed")
        else:
            actions.append(f"KILL_descendant:{pid}" if ok else f"KILL_descendant_failed:{pid}")

    kill_deadline = time.monotonic() + max(0.0, job_kill_wait)
    last_beat = 0.0
    while True:
        now_mono = time.monotonic()
        if now_mono - last_beat >= 0.5:
            beat()
            last_beat = now_mono
        job_now, _svc_now, scan_now = _scan_job_service(state)
        if not job_now and not (isinstance(scan_now, dict) and scan_now.get('unknown')):
            break
        if now_mono >= kill_deadline:
            break
        time.sleep(min(0.2, max(0.0, kill_deadline - now_mono)))

    job_final, _svc_final, scan_final = _scan_job_service(state)
    entry["wrapper_gone"] = not C.proc_alive(wrapper_pid, wrapper_ticks)
    entry["descendants_remaining"] = [
        {"pid": pid, "start_ticks": info["start_ticks"]}
        for pid, info in sorted(job_final.items()) if pid != wrapper_pid
    ]
    entry["scan_state"] = (scan_final or {}).get("state") if isinstance(scan_final, dict) else "unknown"
    entry["scan_unknown"] = list((scan_final or {}).get("unknown") or []) if isinstance(scan_final, dict) else []
    if not entry["wrapper_gone"]:
        entry["wrapper_remaining"] = {"pid": wrapper_pid, "start_ticks": wrapper_ticks}
    report["running_jobs"] = [entry]
    report["_job_remaining_count"] = len(job_final) + len(entry["scan_unknown"])


def _stop_services(state: dict, report: dict, beat,
                   service_grace: float, service_kill_wait: float) -> None:
    services = [s for s in (state.get("services") or []) if isinstance(s, dict)]
    before = {}
    for item in services:
        svc = str(item.get("service") or "")
        if not svc:
            continue
        before[svc] = {"pid": item.get("pid"), "start_ticks": item.get("start_ticks")}
    report["services_before_stop"] = before
    actions = report.setdefault("service_actions", [])

    # TERM every recorded service and any token process in its process tree.
    for item in services:
        svc = str(item.get("service") or "")
        pid, ticks = item.get("pid"), item.get("start_ticks")
        if type(pid) is not int or type(ticks) is not int:
            continue
        if C.proc_alive(pid, ticks):
            ok = C.kill_pid(pid, signal.SIGTERM, ticks)
            actions.append(("TERM_service:" if ok else "TERM_service_failed:") + f"{svc}:{pid}")
        else:
            actions.append(f"service_gone_before_TERM:{svc}:{pid}")
    _job, svc_procs, scan_term = _scan_job_service(state)
    for pid, info in sorted(svc_procs.items()):
        if any(int(s.get("pid", -1)) == pid for s in services if isinstance(s, dict)):
            continue
        if C.proc_alive(pid, info["start_ticks"]):
            C.kill_pid(pid, signal.SIGTERM, info["start_ticks"])
            actions.append(f"TERM_service_descendant:{pid}")

    term_deadline = time.monotonic() + max(0.0, service_grace)
    last_beat = 0.0
    while True:
        now_mono = time.monotonic()
        if now_mono - last_beat >= 0.5:
            beat()
            last_beat = now_mono
        _job_now, svc_now, scan_now = _scan_job_service(state)
        roots_alive = [item for item in services
                       if C.proc_alive(item.get("pid"), item.get("start_ticks"))]
        if not svc_now and not roots_alive and not (isinstance(scan_now, dict) and scan_now.get('unknown')):
            break
        if now_mono >= term_deadline:
            break
        time.sleep(min(0.2, max(0.0, term_deadline - now_mono)))

    # KILL the service process groups directly, not through stop_services.sh.
    _job_after, svc_after, scan_after = _scan_job_service(state)
    for item in services:
        svc = str(item.get("service") or "")
        pid, ticks = item.get("pid"), item.get("start_ticks")
        if type(pid) is not int or type(ticks) is not int:
            continue
        if C.proc_alive(pid, ticks):
            if C.kill_group(pid, signal.SIGKILL, ticks):
                actions.append(f"KILL_service_group:{svc}:{pid}")
            elif C.kill_pid(pid, signal.SIGKILL, ticks):
                actions.append(f"KILL_service_pid:{svc}:{pid}")
            else:
                actions.append(f"KILL_service_failed:{svc}:{pid}")
    for pid, info in sorted(svc_after.items()):
        if not C.proc_alive(pid, info["start_ticks"]):
            continue
        ok = C.kill_pid(pid, signal.SIGKILL, info["start_ticks"])
        actions.append(f"KILL_service_descendant:{pid}" if ok else
                       f"KILL_service_descendant_failed:{pid}")

    kill_deadline = time.monotonic() + max(0.0, service_kill_wait)
    last_beat = 0.0
    while True:
        now_mono = time.monotonic()
        if now_mono - last_beat >= 0.5:
            beat()
            last_beat = now_mono
        _job_now, svc_now, scan_now = _scan_job_service(state)
        roots_alive = [item for item in services
                       if C.proc_alive(item.get("pid"), item.get("start_ticks"))]
        if not svc_now and not roots_alive and not (isinstance(scan_now, dict) and scan_now.get('unknown')):
            break
        if now_mono >= kill_deadline:
            break
        time.sleep(min(0.2, max(0.0, kill_deadline - now_mono)))

    _job_final, svc_final, scan_final = _scan_job_service(state)
    remaining = []
    for svc, info in before.items():
        if C.proc_alive(info.get("pid"), info.get("start_ticks")):
            remaining.append({"service": svc, **info})
    for pid, info in sorted(svc_final.items()):
        if not any(x.get("pid") == pid for x in remaining):
            remaining.append({"service": "service_descendant", "pid": pid,
                              "start_ticks": info["start_ticks"]})
    report["services_remaining"] = remaining
    report["service_scan_state"] = (scan_final or {}).get("state") if isinstance(scan_final, dict) else "unknown"
    report["service_scan_unknown"] = list((scan_final or {}).get("unknown") or []) if isinstance(scan_final, dict) else []


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=None)
    ap.add_argument("--pins", type=Path, default=None)
    ap.add_argument("--ready-fd", type=int, default=None)
    ap.add_argument("--margin-seconds", type=float, default=None)
    ap.add_argument("--grace-seconds", type=float, default=None)
    ap.add_argument("--local-dir", type=Path, default=None)
    ap.add_argument("--state", type=Path, default=None)
    args = ap.parse_args(argv)

    local_dir = (args.local_dir or LOCAL_DIR).resolve()
    state_path = (args.state or (local_dir / "allocation.json")).resolve()
    state = None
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
        _fail_ready(args.ready_fd, "watchdog root differs from local state")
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
    host = str(state.get("host") or socket.gethostname())
    if host != socket.gethostname():
        _fail_ready(args.ready_fd, "local state host differs from this host")
        return 2
    try:
        margin = float(_state_get(state, "margin_seconds", 600.0))
        job_grace = float(_state_get(state, "job_grace_seconds", args.grace_seconds if args.grace_seconds is not None else 30.0))
        service_grace = float(_state_get(state, "service_grace_seconds", 60.0))
        job_kill_wait = float(_state_get(state, "job_kill_wait_seconds", 15.0))
        service_kill_wait = float(_state_get(state, "service_kill_wait_seconds", 15.0))
        copy_timeout = float(_state_get(state, "copy_timeout_seconds", 10.0))
        allowed = float(state["allowed_pair_hours"])
        used_before = float(state["used_before_hours"])
        started_epoch = float(state["started_epoch"])
        deadline_epoch = float(state["deadline_epoch"])
    except Exception as exc:
        _fail_ready(args.ready_fd, f"local allocation state fields invalid: {type(exc).__name__}")
        return 2
    for value, name in ((margin, "margin"), (job_grace, "job_grace"),
                        (service_grace, "service_grace"), (job_kill_wait, "job_kill_wait"),
                        (service_kill_wait, "service_kill_wait"), (copy_timeout, "copy_timeout")):
        if not math.isfinite(value) or value < 0:
            _fail_ready(args.ready_fd, f"{name} is invalid")
            return 2
    if job_grace + service_grace + job_kill_wait + service_kill_wait + copy_timeout > max(0.0, margin) + 1e-6:
        _fail_ready(args.ready_fd, "shutdown step limits exceed the reserved margin")
        return 2
    if time.time() > deadline_epoch:
        _fail_ready(args.ready_fd, "allocation deadline already passed before watchdog start")
        return 2

    heartbeat_path = Path(str(state.get("heartbeat_path") or (local_dir / "watchdog-heartbeat.json")))
    service_dir = root / "service-records"
    service_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    own = C.proc_stat(os.getpid())
    info = own["info"] if own["status"] == "present" else None
    if info is None or info.get("start_ticks") is None:
        _fail_ready(args.ready_fd, "watchdog cannot read its own /proc start ticks")
        return 2
    ticks = int(info["start_ticks"])
    started_utc = C.utc(started_epoch)
    deadline_utc = C.utc(deadline_epoch)
    allocation_end_epoch = float(state.get("allocation_end_epoch") or (deadline_epoch + margin))
    local_record_dir = local_dir / "service-records"
    local_record_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    local_start_name = f"service-start-watchdog-{os.getpid()}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(started_epoch))}.json"
    record_path = service_dir / local_start_name
    start_doc = {
        "schema": "paperb_a4_service_record/v1", "event": "start",
        "service": "watchdog", "started_utc": started_utc,
        "pid": os.getpid(), "start_ticks": ticks, "host": socket.gethostname(),
        "deadline_utc": deadline_utc, "allowed_pair_hours": allowed,
        "used_before_hours": used_before, "margin_seconds": margin,
    }
    try:
        _root_write_record(root, record_path, start_doc)
        C.atomic_write_local(local_record_dir / local_start_name, start_doc)
    except Exception as exc:
        _fail_ready(args.ready_fd, f"cannot write watchdog start record: {type(exc).__name__}")
        return 2
    context = {"schema": "paperb_a4_watchdog_heartbeat/v1", "root": str(root),
               "local_dir": str(local_dir), "host": host}
    _beat(heartbeat_path, os.getpid(), ticks, deadline_epoch, context)
    ready = {
        "ok": True, "pid": os.getpid(), "start_ticks": ticks,
        "record": str(record_path), "started_utc": started_utc,
        "deadline_utc": deadline_utc, "deadline_epoch": deadline_epoch,
        "allocation_end_epoch": allocation_end_epoch,
        "used_before_hours": used_before, "allowed_pair_hours": allowed,
        "margin_seconds": margin, "remaining_seconds": deadline_epoch - started_epoch,
        "host": socket.gethostname(), "local_dir": str(local_dir),
        "state_path": str(state_path), "heartbeat_path": str(heartbeat_path),
    }
    if args.ready_fd is not None:
        try:
            os.write(args.ready_fd, (json.dumps(ready, sort_keys=True) + "\n").encode())
            os.close(args.ready_fd)
        except OSError:
            pass

    stop = {"requested": False, "signal": None}

    def handler(signum, frame):
        stop["requested"] = True
        stop["signal"] = int(signum)

    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, handler)

    started_mono = time.monotonic()
    last_beat = 0.0
    while not stop["requested"]:
        remaining_now = deadline_epoch - time.time()
        if remaining_now <= 0:
            break
        now_mono = time.monotonic()
        if now_mono - last_beat >= 0.5:
            _beat(heartbeat_path, os.getpid(), ticks, deadline_epoch, context)
            last_beat = now_mono
        time.sleep(min(0.1, remaining_now))
    if stop["requested"]:
        return 0

    def beat() -> None:
        _beat(heartbeat_path, os.getpid(), ticks, deadline_epoch, context)

    triggered_epoch = time.time()
    # Re-read local state only (never the shared root) for service records.
    try:
        fresh = _load_json(state_path)
        if fresh.get("token") == token and str(fresh.get("root")) == str(root):
            state = fresh
    except Exception:
        pass
    report: dict = {
        "schema": "paperb_a4_pair_hours_limit/v1",
        "task": "compute/20261217-39",
        "status": "limit_enforced",
        "triggered_by": "watchdog",
        "trigger": "deadline",
        "started_utc": started_utc,
        "deadline_utc": deadline_utc,
        "triggered_utc": C.utc(triggered_epoch),
        "used_before_hours": used_before,
        "allowed_pair_hours": allowed,
        "margin_seconds": margin,
        "reserve_seconds": margin,
        "remaining_seconds_at_start": deadline_epoch - started_epoch,
        "grace_seconds": job_grace,
        "job_grace_seconds": job_grace,
        "service_grace_seconds": service_grace,
        "watchdog_pid": os.getpid(),
        "watchdog_start_ticks": ticks,
        "local_dir": str(local_dir),
    }
    root_tasks: list[dict] = []
    stop_stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    try:
        _stop_job(state, report, beat, local_dir, job_grace, job_kill_wait)
        _stop_services(state, report, beat, service_grace, service_kill_wait)
        # Final token sweep: anything left with the token, or any unresolved
        # unknown scan, is a survivor/STOP and never a clean end.
        _job_end, svc_end, scan_end = _scan_job_service(state)
        all_end = dict((scan_end or {}).get("procs") or {}) if isinstance(scan_end, dict) else {}
        survivors = sorted(all_end)
        for pid in survivors:
            info_pid = all_end[pid]
            C.kill_pid(pid, signal.SIGKILL, info_pid.get("start_ticks"))
        # Unknown own live processes may be killed only after linking them to
        # the allocation by recorded pid/ticks, parent, group or session.
        linked_unknown, unlinked_unknown = C.classify_unknown_links(
            scan_end, state, all_end)
        for item in linked_unknown:
            C.kill_pid(int(item.get("pid")), signal.SIGKILL, item.get("start_ticks"))
        unknown_remaining = list(unlinked_unknown)
        seen_unknown_linked = list(linked_unknown)
        # Bounded rescan: an unknown scan state is never a clean closure.
        if survivors or linked_unknown or unlinked_unknown or not C.scan_is_clean(scan_end):
            for _ in range(3):
                time.sleep(0.1)
                _j3, _s3, scan2 = _scan_job_service(state)
                procs2 = dict((scan2 or {}).get("procs") or {}) if isinstance(scan2, dict) else {}
                for pid, info in procs2.items():
                    C.kill_pid(pid, signal.SIGKILL, info.get("start_ticks"))
                linked2, unlinked2 = C.classify_unknown_links(scan2, state, procs2)
                for item in linked2:
                    C.kill_pid(int(item.get("pid")), signal.SIGKILL, item.get("start_ticks"))
                unknown_remaining = list(unlinked2)
                if not procs2 and not linked2 and not unlinked2 and C.scan_is_clean(scan2):
                    scan_end = scan2
                    survivors = []
                    break
                scan_end = scan2
                survivors = sorted(procs2)
                seen_unknown_linked.extend(linked2)
        stopped_epoch = time.time()
        beat()
        report["stopped_utc"] = C.utc(stopped_epoch)
        report["seconds_from_deadline_to_stop"] = round(stopped_epoch - deadline_epoch, 3)
        report["seconds_from_start_to_stop"] = round(stopped_epoch - started_epoch, 3)
        report["final_pair_hours"] = round(
            used_before + max(0.0, stopped_epoch - started_epoch) / 3600.0, 9)
        report["job_descendants_remaining"] = [
            d for job in report.get("running_jobs", [])
            for d in job.get("descendants_remaining", [])
        ]
        report["final_scan_state"] = (scan_end or {}).get("state") if isinstance(scan_end, dict) else "unknown"
        report["unknown_processes_remaining"] = unknown_remaining
        report["unknown_processes_linked_killed"] = seen_unknown_linked
        too_many = (not C.scan_is_clean(scan_end)) or bool(unknown_remaining) \
            or bool(report.get("services_remaining")) or bool(survivors) \
            or bool(report["job_descendants_remaining"])
        if too_many:
            report["status"] = "survivors"
            report["survivor_pids"] = survivors
        else:
            report["status"] = "limit_enforced"
        # Local service stop records (copied to the root only after all kills).
        # On survivors the pair-hour intervals must stay open (pair time keeps counting).
        if report["status"] == "limit_enforced":
            for item in state.get("services") or []:
                if not isinstance(item, dict):
                    continue
                svc = str(item.get("service") or "")
                pid, tks = item.get("pid"), item.get("start_ticks")
                if not svc or type(pid) is not int or type(tks) is not int:
                    continue
                stop_doc = {
                    "schema": "paperb_a4_service_record/v1", "event": "stop",
                    "service": svc, "stopped_utc": report["stopped_utc"],
                    "pid": pid, "start_ticks": tks, "host": host,
                    "signalled": True, "forced_kill": True, "reason": "pair_hours_limit",
                }
                name = f"service-stop-{svc}-{pid}-{stop_stamp}.json"
                C.atomic_write_local(local_record_dir / name, stop_doc)
                root_tasks.append({"src": str(local_record_dir / name),
                                   "dst": str(service_dir / name)})
            stop_doc = {
                "schema": "paperb_a4_service_record/v1", "event": "stop",
                "service": "watchdog", "stopped_utc": report["stopped_utc"],
                "pid": os.getpid(), "start_ticks": ticks, "host": host,
                "signalled": False, "forced_kill": False, "reason": "pair_hours_limit",
            }
            watchdog_stop_name = f"service-stop-watchdog-{os.getpid()}-{stop_stamp}.json"
            C.atomic_write_local(local_record_dir / watchdog_stop_name, stop_doc)
            report["watchdog_stop_record"] = f"service-records/{watchdog_stop_name}"
            root_tasks.append({"src": str(local_record_dir / watchdog_stop_name),
                               "dst": str(service_dir / watchdog_stop_name)})
        # Write local limit record first, then copy to root via a bounded child.
        local_limit = local_dir / "pair-hours-limit.json"
        C.atomic_write_local(local_limit, report)
        root_tasks.insert(0, {"src": str(local_limit), "dst": str(root / "pair-hours-limit.json")})
        copy_result = C.copy_files_bounded(root_tasks, copy_timeout, local_dir, local_py)
        report_copy = dict(report)
        report_copy["root_copy"] = copy_result
        C.atomic_write_local(local_limit, report_copy)
        C.atomic_write_local(local_dir / "watchdog-done.json", {
            "schema": "paperb_a4_watchdog_done/v1", "pid": os.getpid(),
            "start_ticks": ticks, "done_utc": C.utc(), "status": report["status"],
        })
        return 0 if report["status"] == "limit_enforced" else 1
    except BaseException as exc:  # noqa: BLE001 - always leave local records
        report["status"] = "limit_error"
        report["error_code"] = type(exc).__name__
        report["error"] = f"{type(exc).__name__}: {exc}"
        try:
            local_limit = local_dir / "pair-hours-limit.json"
            C.atomic_write_local(local_limit, report)
            C.atomic_write_local(local_dir / "watchdog-done.json", {
                "schema": "paperb_a4_watchdog_done/v1", "pid": os.getpid(),
                "start_ticks": ticks, "done_utc": C.utc(), "status": "limit_error",
            })
        except Exception:
            pass
        return 2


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
