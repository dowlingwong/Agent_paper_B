#!/bin/bash
# §4A stop the proposer and sidecar services named by the open start records in
# service-records/ and write their stop records.  Only the recorded process id with
# the same start ticks is signalled; any mismatch leaves the scene untouched.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY=/home/dwong/anaconda3/bin/python3
if [ ! -x "$PY" ]; then PY=python3; fi
exec "$PY" -B - "$ROOT" <<'PY'
import json
import os
import signal
import socket
import sys
import time
from pathlib import Path

root = Path(sys.argv[1]).resolve()
service_dir = root / "service-records"


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def write_json_atomic(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    raw = (json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    tmp = path.with_name(path.name + ".tmp")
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


def record_event(doc, path: Path) -> str:
    event = str(doc.get("event") or doc.get("kind") or doc.get("record_type")
                or doc.get("action") or "").strip().lower()
    if not event:
        if path.name.startswith("service-start"):
            event = "start"
        elif path.name.startswith("service-stop"):
            event = "stop"
    return event


def record_key(doc) -> str:
    return str(doc.get("service_id") or doc.get("service") or doc.get("service_name")
               or doc.get("name") or doc.get("id") or "").strip()


def open_start_records():
    starts, stops = {}, {}
    if not service_dir.is_dir():
        return {}
    for path in sorted(service_dir.glob("*.json")):
        try:
            doc = json.loads(path.read_text())
        except (OSError, ValueError) as exc:
            raise SystemExit(f"STOP: service record {path} unreadable: {exc}") from None
        if not isinstance(doc, dict):
            raise SystemExit(f"STOP: service record {path} is not a JSON object")
        event = record_event(doc, path)
        key = record_key(doc)
        if not key:
            raise SystemExit(f"STOP: service record {path} lacks a service key")
        if event in ("start", "up", "started", "service_start"):
            starts.setdefault(key, []).append((path, doc))
        elif event in ("stop", "down", "stopped", "service_stop"):
            stops.setdefault(key, []).append((path, doc))
        else:
            raise SystemExit(f"STOP: service record {path} has unknown event {event!r}")
    out = {}
    for key in sorted(set(starts) | set(stops)):
        st, sp = starts.get(key, []), stops.get(key, [])
        if len(sp) > len(st):
            raise SystemExit(f"STOP: service {key!r} has a stop record without a start record")
        if len(st) > len(sp) + 1:
            raise SystemExit(f"STOP: service {key!r} has more than one open start interval")
        if len(st) > len(sp):
            out[key] = st[-1]
    return out


def proc_state_ticks(pid: int):
    try:
        stat = Path(f"/proc/{pid}/stat").read_bytes()
        rest = stat[stat.rindex(b")") + 2:].split()
        return rest[0].decode("ascii", "replace"), int(rest[19])
    except Exception:
        return None, None


def stop_process(service: str, path: Path, doc: dict) -> dict:
    if doc.get("host") != socket.gethostname():
        raise RuntimeError(
            f"service {service} record {path} host {doc.get('host')!r} differs from {socket.gethostname()!r}")
    pid = doc.get("pid")
    ticks = doc.get("start_ticks")
    if type(pid) is not int or pid <= 0 or type(ticks) is not int or ticks <= 0:
        raise RuntimeError(f"service {service} record {path} lacks pid or start_ticks")
    state, actual = proc_state_ticks(pid)
    signalled = False
    forced = False
    if state is not None and state not in ("Z", "X"):
        if actual != ticks:
            raise RuntimeError(
                f"service {service} pid {pid} start ticks {actual} differ from recorded {ticks}; "
                "refusing to signal")
        try:
            os.kill(pid, signal.SIGTERM)
            signalled = True
        except ProcessLookupError:
            pass
        deadline = time.monotonic() + 10.0
        while time.monotonic() < deadline:
            state, actual = proc_state_ticks(pid)
            if state is None or state in ("Z", "X"):
                break
            time.sleep(0.1)
        else:
            try:
                if proc_state_ticks(pid)[1] == ticks:
                    os.kill(pid, signal.SIGKILL)
                    forced = True
            except ProcessLookupError:
                pass
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline:
                state, actual = proc_state_ticks(pid)
                if state is None or state in ("Z", "X"):
                    break
                time.sleep(0.1)
    stop_path = service_dir / (
        f"service-stop-{service}-{pid}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json")
    write_json_atomic(stop_path, {
        "schema": "paperb_a4_service_record/v1",
        "event": "stop",
        "service": service,
        "stopped_utc": utc(),
        "pid": pid,
        "start_ticks": ticks,
        "host": socket.gethostname(),
        "signalled": signalled,
        "forced_kill": forced,
    })
    return {"service": service, "pid": pid, "stop_record": str(stop_path),
            "signalled": signalled, "forced_kill": forced}


open_records = open_start_records()
if not open_records:
    print(json.dumps({"status": "no_open_service_records", "services": []}, sort_keys=True))
    raise SystemExit(0)

skip_watchdog = os.environ.get("A4_STOP_SKIP_WATCHDOG") == "1"
# Stop services, then the backstop, then the watchdog: stopping the watchdog
# first would make the independent backstop trigger on a normal shutdown.
ordered = [s for s in ("sidecar", "proposer", "backstop") if s in open_records]
if not skip_watchdog and "watchdog" in open_records:
    ordered.append("watchdog")
ordered += sorted(k for k in open_records if k not in ordered and not (skip_watchdog and k == "watchdog"))
stopped = []
errors = []
for service in ordered:
    path, doc = open_records[service]
    try:
        stopped.append(stop_process(service, path, doc))
    except Exception as exc:
        errors.append({"service": service, "error": f"{type(exc).__name__}: {exc}"})
print(json.dumps({"status": "stopped" if not errors else "STOP",
                  "services": stopped, "errors": errors}, indent=1, sort_keys=True))
raise SystemExit(0 if not errors else 2)
PY
