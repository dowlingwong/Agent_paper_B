#!/usr/bin/env python3
"""§4A pair-hours watchdog (compute/20261217-27, tier 2, no launch).

Started by scripts/start_services.sh before the two services, in its own session.
It reads the pair-hours already used from the same union of service and lease
intervals as a4_job._pair_hours_before, takes the hard total allowance from the
pins (limits.pair_hours_first + limits.pair_hours_retry) and sets one absolute
deadline with a shutdown margin.  At the deadline it ends the running job through
the lease wrapper (TERM, then KILL after a grace time), stops both services,
checks that recorded processes are gone, writes the stop records and
pair-hours-limit.json.  It only signals processes named in this study's records
with equal start ticks.  SIGTERM/SIGINT is a normal shutdown and writes no limit.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import a4_job as AJ  # noqa: E402


def utc(epoch: float | None = None) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if epoch is None else epoch))


def atomic_write(path: Path, obj) -> None:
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


def proc_alive(pid, ticks=None) -> bool:
    state, actual = AJ._proc_state_start(pid)
    if state is None or state in ("Z", "X"):
        return False
    if ticks is not None and actual != ticks:
        return False
    return True


def proc_descendants(pid: int) -> list[dict]:
    """Processes on this host whose ancestor chain includes pid (names/ticks only)."""
    parents: dict[int, int] = {}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            stat = (entry / "stat").read_text()
            rest = stat[stat.rindex(")") + 2:].split()
            parents[int(entry.name)] = int(rest[1])
        except Exception:
            continue
    found: dict[int, dict] = {}
    changed = True
    ancestors = {int(pid)}
    while changed:
        changed = False
        for child, parent in list(parents.items()):
            if parent in ancestors and child not in ancestors:
                ancestors.add(child)
                changed = True
    for child in sorted(ancestors - {int(pid)}):
        state, ticks = AJ._proc_state_start(child)
        if state is not None and state not in ("Z", "X"):
            found[child] = {"pid": child, "start_ticks": ticks}
    return list(found.values())


def open_services() -> dict[str, dict]:
    out: dict[str, dict] = {}
    service_dir = ROOT / "service-records"
    if not service_dir.is_dir():
        return out
    starts: dict[str, list[tuple[Path, dict]]] = {}
    stops: dict[str, list[tuple[Path, dict]]] = {}
    for path in sorted(service_dir.glob("*.json")):
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(doc, dict):
            continue
        event = str(doc.get("event") or "").strip().lower()
        key = str(doc.get("service") or doc.get("service_id") or "").strip()
        if not key:
            continue
        if event == "start":
            starts.setdefault(key, []).append((path, doc))
        elif event == "stop":
            stops.setdefault(key, []).append((path, doc))
    for key, st in starts.items():
        sp = stops.get(key, [])
        if len(st) > len(sp):
            out[key] = st[-1][1]
    return out


def running_leases() -> list[dict]:
    lease_dir = ROOT / "lease-records"
    if not lease_dir.is_dir():
        return []
    released: set[Path] = set()
    for path in sorted(lease_dir.glob("lease-release-*.json")):
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if isinstance(doc, dict) and doc.get("running_record_path"):
            released.add(Path(str(doc["running_record_path"])).resolve())
    out: list[dict] = []
    for path in sorted(lease_dir.glob("lease-running-*.json")):
        resolved = path.resolve()
        if resolved in released:
            continue
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError):
            continue
        if not isinstance(doc, dict):
            continue
        suffix = path.name[len("lease-running-"):]
        end_path = lease_dir / ("lease-guardian-end-" + suffix)
        out.append({"path": str(path), "doc": doc,
                    "guardian_end": end_path.is_file()})
    return out


def stop_running_job(grace: float, report: dict) -> None:
    jobs = []
    for item in running_leases():
        doc = item["doc"]
        wrapped = doc.get("lease_wrapper_pid")
        ticks = doc.get("lease_wrapper_start_ticks")
        job_id = doc.get("lease_job_id")
        entry = {"path": item["path"], "job_id": job_id, "lease_wrapper_pid": wrapped,
                 "lease_wrapper_start_ticks": ticks, "guardian_end_present": item["guardian_end"],
                 "actions": []}
        if not proc_alive(wrapped, ticks):
            if not item["guardian_end"]:
                entry["actions"].append("wrapper_not_alive_without_end_record")
            jobs.append(entry)
            continue
        descendants = proc_descendants(wrapped)
        entry["descendants_at_start"] = descendants
        try:
            os.kill(int(wrapped), signal.SIGTERM)
            entry["actions"].append("TERM_wrapper")
        except ProcessLookupError:
            entry["actions"].append("wrapper_gone_before_TERM")
        deadline = time.monotonic() + grace
        while time.monotonic() < deadline and proc_alive(wrapped, ticks):
            time.sleep(0.05)
        if proc_alive(wrapped, ticks):
            try:
                os.kill(int(wrapped), signal.SIGKILL)
                entry["actions"].append("KILL_wrapper_after_grace")
            except ProcessLookupError:
                entry["actions"].append("wrapper_gone_before_KILL")
        deadline = time.monotonic() + grace + 15.0
        while time.monotonic() < deadline and (proc_alive(wrapped, ticks)
                                               or any(proc_alive(d["pid"], d["start_ticks"])
                                                      for d in descendants)):
            time.sleep(0.05)
        entry["wrapper_gone"] = not proc_alive(wrapped, ticks)
        # KILL every recorded descendant with equal start ticks, then wait shortly and list again.
        to_kill = [d for d in descendants if proc_alive(d["pid"], d["start_ticks"])]
        for d in to_kill:
            try:
                os.kill(int(d["pid"]), signal.SIGKILL)
                entry["actions"].append("KILL_descendant:" + str(d["pid"]))
            except ProcessLookupError:
                entry["actions"].append("descendant_gone_before_KILL:" + str(d["pid"]))
        kill_deadline = time.monotonic() + 2.0
        while time.monotonic() < kill_deadline and any(
                proc_alive(d["pid"], d["start_ticks"]) for d in descendants):
            time.sleep(0.05)
        entry["descendants_remaining"] = [d for d in descendants
                                          if proc_alive(d["pid"], d["start_ticks"])]
        jobs.append(entry)
    report["running_jobs"] = jobs


def forced_stop_services(report: dict) -> None:
    before = {}
    for svc, doc in open_services().items():
        if svc == "watchdog":
            continue
        before[svc] = {"pid": doc.get("pid"), "start_ticks": doc.get("start_ticks")}
    report["services_before_stop"] = before
    script = ROOT / "scripts" / "stop_services.sh"
    env = os.environ.copy()
    env["A4_STOP_SKIP_WATCHDOG"] = "1"
    if script.is_file():
        try:
            proc = subprocess.run(["bash", str(script)], env=env, capture_output=True,
                                  text=True, timeout=120)
            report["stop_services_rc"] = proc.returncode
            report["stop_services_stdout"] = proc.stdout[-4000:]
            report["stop_services_stderr"] = proc.stderr[-4000:]
        except Exception as exc:  # noqa: BLE001 - recorded in the limit file
            report["stop_services_rc"] = None
            report["stop_services_error"] = f"{type(exc).__name__}: {exc}"
    else:
        report["stop_services_rc"] = None
        report["stop_services_error"] = f"missing {script}"
    remaining = []
    for svc, info in before.items():
        if proc_alive(info.get("pid"), info.get("start_ticks")):
            remaining.append({"service": svc, **info})
    report["services_remaining"] = remaining


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=ROOT)
    ap.add_argument("--pins", type=Path, required=True)
    ap.add_argument("--ready-fd", type=int, default=None)
    ap.add_argument("--margin-seconds", type=float, default=None)
    ap.add_argument("--grace-seconds", type=float, default=None)
    args = ap.parse_args(argv)
    root = args.root.resolve()
    if root != ROOT:
        raise SystemExit(f"STOP: watchdog root {root} differs from script root {ROOT}")
    pins = json.loads(Path(args.pins).read_text())
    limits = pins.get("limits") or {}
    try:
        allowed = float(limits["pair_hours_first"]) + float(limits["pair_hours_retry"])
    except (KeyError, TypeError, ValueError):
        raise SystemExit("STOP: pins limits lack pair_hours_first/pair_hours_retry")
    if not math.isfinite(allowed) or allowed <= 0:
        raise SystemExit("STOP: allowed pair-hours is not positive and finite")
    margin = args.margin_seconds
    if margin is None:
        margin = float(os.environ.get("A4_WATCHDOG_MARGIN_SECONDS", "120"))
    grace = args.grace_seconds
    if grace is None:
        grace = float(os.environ.get("A4_WATCHDOG_GRACE_SECONDS", "15"))
    if not math.isfinite(margin) or margin < 0:
        raise SystemExit("STOP: watchdog margin is invalid")
    if not math.isfinite(grace) or grace <= 0:
        raise SystemExit("STOP: watchdog grace is invalid")
    service_dir = ROOT / "service-records"
    service_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    try:
        used_before = AJ._used_pair_hours()
    except SystemExit as exc:
        _fail_ready(args.ready_fd, f"pair-hours scan refused: {exc}")
        return 2
    remaining = (allowed - used_before) * 3600.0 - margin
    if remaining <= 0:
        atomic_write(ROOT / "pair-hours-limit.json", {
            "schema": "paperb_a4_pair_hours_limit/v1",
            "task": "compute/20261217-27",
            "status": "refused_at_start_no_remaining_after_margin",
            "triggered_utc": utc(),
            "used_before_hours": used_before,
            "allowed_pair_hours": allowed,
            "margin_seconds": margin,
            "remaining_seconds_at_start": remaining,
        })
        _fail_ready(args.ready_fd, "no remaining pair-hours after the shutdown margin")
        return 2
    started_epoch = time.time()
    deadline_epoch = started_epoch + remaining
    _state, ticks = AJ._proc_state_start(os.getpid())
    if ticks is None:
        _fail_ready(args.ready_fd, "watchdog cannot read its own /proc start ticks")
        return 2
    started_utc = utc(started_epoch)
    deadline_utc = utc(deadline_epoch)
    record_path = service_dir / (
        f"service-start-watchdog-{os.getpid()}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(started_epoch))}.json")
    try:
        atomic_write(record_path, {
            "schema": "paperb_a4_service_record/v1",
            "event": "start",
            "service": "watchdog",
            "started_utc": started_utc,
            "pid": os.getpid(),
            "start_ticks": ticks,
            "host": socket.gethostname(),
            "deadline_utc": deadline_utc,
            "allowed_pair_hours": allowed,
            "used_before_hours": used_before,
            "margin_seconds": margin,
        })
    except Exception as exc:  # noqa: BLE001
        _fail_ready(args.ready_fd, f"cannot write watchdog start record: {exc}")
        return 2
    ready = {"ok": True, "pid": os.getpid(), "start_ticks": ticks,
             "record": str(record_path), "started_utc": started_utc,
             "deadline_utc": deadline_utc, "deadline_epoch": deadline_epoch,
             "used_before_hours": used_before, "allowed_pair_hours": allowed,
             "margin_seconds": margin, "remaining_seconds": remaining,
             "host": socket.gethostname()}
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
    while not stop["requested"]:
        remaining_now = deadline_epoch - time.time()
        if remaining_now <= 0:
            break
        time.sleep(min(0.2, remaining_now))
    if stop["requested"]:
        return 0
    triggered_epoch = time.time()
    report: dict = {
        "schema": "paperb_a4_pair_hours_limit/v1",
        "task": "compute/20261217-27",
        "status": "limit_enforced",
        "started_utc": started_utc,
        "deadline_utc": deadline_utc,
        "triggered_utc": utc(triggered_epoch),
        "used_before_hours": used_before,
        "allowed_pair_hours": allowed,
        "margin_seconds": margin,
        "remaining_seconds_at_start": remaining,
        "grace_seconds": grace,
        "watchdog_pid": os.getpid(),
        "watchdog_start_ticks": ticks,
    }
    try:
        stop_running_job(grace, report)
        forced_stop_services(report)
        stopped_epoch = time.time()
        stop_path = service_dir / (
            f"service-stop-watchdog-{os.getpid()}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime(stopped_epoch))}.json")
        atomic_write(stop_path, {
            "schema": "paperb_a4_service_record/v1",
            "event": "stop",
            "service": "watchdog",
            "stopped_utc": utc(stopped_epoch),
            "pid": os.getpid(),
            "start_ticks": ticks,
            "host": socket.gethostname(),
            "signalled": False,
            "forced_kill": False,
            "reason": "pair_hours_limit",
        })
        report["watchdog_stop_record"] = str(stop_path)
        report["stopped_utc"] = utc(stopped_epoch)
        report["final_pair_hours"] = AJ._used_pair_hours()
        report["seconds_from_deadline_to_stop"] = round(stopped_epoch - deadline_epoch, 3)
        report["seconds_from_start_to_stop"] = round(stopped_epoch - started_epoch, 3)
        observed_path = pins.get("observed_path")
        if observed_path and Path(observed_path).is_file():
            try:
                report["observed_lease_at_end"] = json.loads(Path(observed_path).read_text()).get("lease")
            except (OSError, ValueError):
                report["observed_lease_at_end"] = None
        descendants_left = [d for job in report.get("running_jobs", [])
                            for d in job.get("descendants_remaining", [])]
        report["job_descendants_remaining"] = descendants_left
        if report.get("services_remaining") or descendants_left:
            report["status"] = "limit_enforced_with_remaining_processes"
        atomic_write(ROOT / "pair-hours-limit.json", report)
    except BaseException as exc:  # noqa: BLE001 - always leave the limit record
        report["status"] = "limit_error"
        report["error"] = f"{type(exc).__name__}: {exc}"
        try:
            atomic_write(ROOT / "pair-hours-limit.json", report)
        except Exception:
            pass
        return 2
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
