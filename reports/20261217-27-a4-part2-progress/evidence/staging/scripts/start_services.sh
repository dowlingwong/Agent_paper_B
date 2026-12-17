#!/bin/bash
# §4A start the proposer and sidecar services and write their start records under
# service-records/ before either model loads.  Records hold UTC start, process id,
# start ticks and host.  Run scripts/stop_services.sh to stop and close them.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY=/home/dwong/anaconda3/bin/python3
if [ ! -x "$PY" ]; then PY=python3; fi
exec "$PY" -B - "$ROOT" <<'PY'
import json
import os
import select
import signal
import socket
import sys
import time
import urllib.request
from pathlib import Path

root = Path(sys.argv[1]).resolve()
pins = json.loads((root / "pins-full.json").read_text())
service_dir = root / "service-records"
log_dir = root / "service-logs"
runtime = pins.get("runtime") or {}
route = (pins.get("d3") or {}).get("route") or {}

SIDECAR_CODE = r'''
import json, os, sys, time
from pathlib import Path
from urllib.parse import urlparse
root = Path(sys.argv[1]).resolve()
src = root / "src"
harness = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
pydeps = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
for p in (str(pydeps), str(src), str(harness / "src")):
    if p not in sys.path:
        sys.path.insert(0, p)
os.environ["AR_HARNESS_ROOT"] = str(harness)
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
pins = json.loads((root / "pins-full.json").read_text())
url = pins["a4_pins"]["sidecar"]["url"]
port = urlparse(url).port
if not port:
    raise SystemExit("STOP: sidecar url lacks a port")
from r1.c3 import d3c_sidecar as C
dep = C.bind_d3c_a5(
    record_path=src / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
    record_sha256="4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
    artifacts=Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts"),
    base=Path("/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base"),
    host_config=src / "r1/scripts/configs/trackp_ada_v1.json",
    manifest_path=src / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
)
sidecar = C.serve(dep)
started = sidecar.start("127.0.0.1", port)
print(json.dumps({"url": started, "pid": os.getpid(), "digest": sidecar.digest,
                  "version": sidecar.version}, sort_keys=True), flush=True)
while True:
    time.sleep(3600)
'''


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


def proc_start_ticks(pid: int):
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
        rest = stat[stat.rindex(")") + 2:].split()
        return rest[0], int(rest[19])
    except Exception:
        return None, None


def spawn_blocked(argv, env, log_path: Path):
    r_fd, w_fd = os.pipe()
    pid = os.fork()
    if pid == 0:
        try:
            os.close(w_fd)
            os.read(r_fd, 1)
            os.close(r_fd)
            os.setsid()
            log_path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
            fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            os.dup2(fd, 1)
            os.dup2(fd, 2)
            if fd > 2:
                os.close(fd)
            os.chdir(str(root))
            os.execvpe(argv[0], [str(a) for a in argv], env)
        except BaseException:
            os._exit(127)
    os.close(r_fd)
    return pid, w_fd


def wait_health(url: str, pid: int, service: str) -> dict:
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    while True:
        try:
            with opener.open(url, timeout=3) as response:
                if response.status == 200:
                    raw = response.read()
                    try:
                        doc = json.loads(raw.decode("utf-8")) if raw else {}
                    except ValueError:
                        doc = {}
                    return doc if isinstance(doc, dict) else {}
        except Exception:
            pass
        wpid, _status = os.waitpid(pid, os.WNOHANG)
        if wpid == pid:
            raise RuntimeError(f"{service} exited before its health endpoint answered")
        state, _ticks = proc_start_ticks(pid)
        if state is None or state in ("Z", "X"):
            raise RuntimeError(f"{service} process {pid} is not alive before health")
        time.sleep(0.2)


open_records = open_start_records()
if open_records:
    raise SystemExit(
        "STOP: open service start records already exist for " + ", ".join(sorted(open_records))
        + "; run scripts/stop_services.sh first")
if (root / "pair-hours-limit.json").exists():
    raise SystemExit(
        f"STOP: pair-hours limit was reached; {root / 'pair-hours-limit.json'} exists")

proposer_argv = runtime.get("proposer_service_argv") or route.get("server_argv")
if not isinstance(proposer_argv, list) or not proposer_argv:
    raise SystemExit("STOP: pins have no proposer service argv")
sidecar_argv = runtime.get("sidecar_service_argv")
if not sidecar_argv:
    controller_python = ((route.get("controller_environment") or {}).get("python")
                         or "/home/dwong/anaconda3/bin/python3")
    sidecar_argv = [controller_python, "-B", "-c", SIDECAR_CODE, str(root)]
if not isinstance(sidecar_argv, list) or not sidecar_argv:
    raise SystemExit("STOP: pins have no sidecar service argv")

proposer_health = runtime.get("proposer_health_url") or (
    str((pins.get("d3", {}).get("proposer") or {}).get("base_url", "")).rstrip("/") + "/health")
sidecar_url = ((pins.get("a4_pins") or {}).get("sidecar") or {}).get("url") \
    or route.get("sidecar_url")
sidecar_health = runtime.get("sidecar_health_url") or (str(sidecar_url).rstrip("/") + "/health")
if not proposer_health or not sidecar_health:
    raise SystemExit("STOP: pins lack a service health URL")

base_env = os.environ.copy()
for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    base_env.pop(key, None)
base_env["no_proxy"] = "127.0.0.1,localhost"
base_env["NO_PROXY"] = "127.0.0.1,localhost"
proposer_env = base_env.copy()
for key in list(proposer_env):
    if key.startswith("LLAMA_ARG_") or key == "LLAMA_API_KEY":
        proposer_env.pop(key, None)
proposer_env["CUDA_VISIBLE_DEVICES"] = os.environ.get("A4_PROPOSER_CUDA_VISIBLE_DEVICES", "0")
proposer_env["OMP_NUM_THREADS"] = "16"
sidecar_env = base_env.copy()
sidecar_env["CUDA_VISIBLE_DEVICES"] = os.environ.get("A4_SIDECAR_CUDA_VISIBLE_DEVICES", "1")

service_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
log_dir.mkdir(parents=True, exist_ok=True, mode=0o700)

# Start the pair-hours watchdog in its own session before either model loads.
watchdog_path = root / "scripts" / "pair_hours_watchdog.py"
if not watchdog_path.is_file():
    raise SystemExit(f"STOP: pair-hours watchdog script is missing: {watchdog_path}")
w_r, w_w = os.pipe()
os.set_inheritable(w_w, True)
watchdog_pid = os.fork()
if watchdog_pid == 0:
    try:
        os.close(w_r)
        os.setsid()
        log_path = log_dir / "watchdog.log"
        fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        devnull = os.open(os.devnull, os.O_RDONLY)
        os.dup2(devnull, 0)
        os.dup2(fd, 1)
        os.dup2(fd, 2)
        if devnull > 2:
            os.close(devnull)
        if fd > 2:
            os.close(fd)
        os.chdir(str(root))
        os.execvpe(sys.executable or "python3",
                   [sys.executable or "python3", "-B", str(watchdog_path),
                    "--root", str(root), "--pins", str(root / "pins-full.json"),
                    "--ready-fd", str(w_w)], base_env)
    except BaseException:
        os._exit(127)
os.close(w_w)
ready_raw = b""
ready_deadline = time.monotonic() + 30.0
while time.monotonic() < ready_deadline:
    wait = max(0.0, ready_deadline - time.monotonic())
    rlist, _wlist, _xlist = select.select([w_r], [], [], wait)
    if not rlist:
        break
    try:
        chunk = os.read(w_r, 65536)
    except OSError:
        break
    if not chunk:
        break
    ready_raw += chunk
    if b"\n" in ready_raw:
        break
os.close(w_r)
try:
    ready_doc = json.loads(ready_raw.decode("utf-8").strip().splitlines()[0])
except Exception:
    ready_doc = {}
w_state, w_ticks = proc_start_ticks(watchdog_pid)
if not (ready_doc.get("ok") is True and ready_doc.get("pid") == watchdog_pid
        and w_state not in (None, "Z", "X") and w_ticks == ready_doc.get("start_ticks")
        and ready_doc.get("record") and Path(str(ready_doc["record"])).is_file()):
    if w_state not in (None, "Z", "X"):
        try:
            os.kill(watchdog_pid, signal.SIGKILL)
        except OSError:
            pass
    detail = ready_doc.get("error") if isinstance(ready_doc, dict) else None
    raise SystemExit(
        "STOP: pair-hours watchdog failed to start: "
        + (detail or ready_raw.decode("utf-8", "replace").strip()[:500] or "no ready message"))

spawned = []
try:
    for service, argv, env in (("sidecar", sidecar_argv, sidecar_env),
                               ("proposer", proposer_argv, proposer_env)):
        pid, release_fd = spawn_blocked(argv, env, log_dir / f"{service}.log")
        state, ticks = proc_start_ticks(pid)
        if state is None or state in ("Z", "X") or ticks is None:
            try:
                os.kill(pid, 9)
            except OSError:
                pass
            os.close(release_fd)
            raise RuntimeError(f"{service} did not stay alive before its start record")
        record_path = service_dir / (
            f"service-start-{service}-{pid}-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.json")
        write_json_atomic(record_path, {
            "schema": "paperb_a4_service_record/v1",
            "event": "start",
            "service": service,
            "started_utc": utc(),
            "pid": pid,
            "start_ticks": ticks,
            "host": socket.gethostname(),
        })
        spawned.append({"service": service, "pid": pid, "start_ticks": ticks,
                        "record": str(record_path), "release_fd": release_fd})
    for item in spawned:
        os.write(item["release_fd"], b"1")
        os.close(item["release_fd"])
except BaseException:
    for item in spawned:
        try:
            os.close(item["release_fd"])
        except OSError:
            pass
        try:
            os.kill(item["pid"], 9)
        except OSError:
            pass
    raise

sidecar_health_doc = wait_health(sidecar_health, next(i["pid"] for i in spawned if i["service"] == "sidecar"), "sidecar")
proposer_health_doc = wait_health(proposer_health, next(i["pid"] for i in spawned if i["service"] == "proposer"), "proposer")

expected_sidecar_digest = ((pins.get("a4_pins") or {}).get("sidecar") or {}).get("expected_digest")
if expected_sidecar_digest and sidecar_health_doc.get("digest") != expected_sidecar_digest:
    raise SystemExit(
        f"STOP: sidecar health digest {sidecar_health_doc.get('digest')!r} "
        f"differs from pinned {expected_sidecar_digest!r}")

print(json.dumps({
    "status": "started",
    "host": socket.gethostname(),
    "watchdog": {k: v for k, v in ready_doc.items() if k != "ok"},
    "services": [{k: v for k, v in item.items() if k != "release_fd"} for item in spawned],
    "sidecar_health": sidecar_health_doc,
    "proposer_health": proposer_health_doc,
}, indent=1, sort_keys=True))
PY
