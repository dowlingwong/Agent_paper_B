#!/bin/bash
# §4A start the proposer and sidecar services and write their start records under
# service-records/ before either model loads.  Records hold UTC start, process id,
# start ticks and host.  Before the services start, a private local copy of the
# pair-hours watchdog, its interpreter helper and its state is made on local disk;
# a second local backstop is started in its own session.  The services (and later
# the wrapper/job, through the allocation-token file) inherit one random allocation
# token.  Run scripts/stop_services.sh to stop and close the records.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ -z "${A4_SCOPE_UNIT:-}" ]; then
  exec /usr/bin/python3 -B "$ROOT/scripts/allocation_scope.py" "$ROOT" "$0" "$@"
fi
/usr/bin/python3 -B - "$A4_SCOPE_UNIT" <<'PY' || { echo "STOP: process /proc/self/cgroup does not end in A4_SCOPE_UNIT" >&2; exit 2; }
import sys
from pathlib import Path
unit = sys.argv[1].strip()
if not unit:
    raise SystemExit(2)
try:
    lines = Path("/proc/self/cgroup").read_bytes().decode("utf-8", "replace").splitlines()
except OSError:
    raise SystemExit(2)
ok = False
for line in lines:
    parts = line.split(":", 2)
    path = parts[2] if len(parts) == 3 else ""
    if path == unit or path == "/" + unit or path.endswith("/" + unit):
        ok = True
        break
if not ok:
    print(f"STOP: /proc/self/cgroup does not end in A4_SCOPE_UNIT {unit!r}", file=sys.stderr)
    raise SystemExit(2)
PY
# Remove a stale allocation-token before anything else (compute/20261217-30).
rm -f "$ROOT/allocation-token"
LOCAL_PY=/usr/bin/python3
if [ ! -x "$LOCAL_PY" ]; then
  echo "STOP: local interpreter $LOCAL_PY missing or not executable" >&2
  exit 2
fi
PY=/home/dwong/anaconda3/bin/python3
if [ ! -x "$PY" ]; then PY=python3; fi
# Controller client packages: verify the deployed folder once before any service starts.
if [ ! -d "$ROOT/clientdeps" ] || [ ! -f "$ROOT/clientdeps.sha256" ]; then
  echo "STOP: clientdeps folder or digest list missing under $ROOT" >&2
  exit 2
fi
( cd "$ROOT" && sha256sum -c clientdeps.sha256 >/dev/null ) || {
  echo "STOP: clientdeps digest check failed under $ROOT" >&2
  exit 2
}
exec "$PY" -B - "$ROOT" <<'PY'
import hashlib
import json
import math
import os
import select
import signal
import socket
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

root = Path(sys.argv[1]).resolve()
LOCAL_PY = "/usr/bin/python3"
try:
    import hashlib as _hashlib
    _lp = Path(LOCAL_PY)
    if not _lp.is_file() or not os.access(str(_lp), os.X_OK):
        raise RuntimeError("missing or not executable")
    _lh = _hashlib.sha256()
    with _lp.open("rb") as _fh:
        for _chunk in iter(lambda: _fh.read(1 << 20), b""):
            _lh.update(_chunk)
    local_interpreter = {"path": LOCAL_PY, "real_path": os.path.realpath(LOCAL_PY),
                         "sha256": _lh.hexdigest()}
except Exception as _exc:
    raise SystemExit(f"STOP: local interpreter {LOCAL_PY} unavailable: {_exc}") from None
pins = json.loads((root / "pins-full.json").read_text())
if "A4_WATCHDOG_MARGIN_SECONDS" in os.environ and pins.get("a4_test_margin_override") is not True:
    raise SystemExit(
        "STOP: A4_WATCHDOG_MARGIN_SECONDS is set on pins without the staging test marker "
        "a4_test_margin_override=true")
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
    base=root / "models" / "qwen3.5-4b-base",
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


def utc(epoch=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if epoch is None else epoch))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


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


def write_text_atomic(path: Path, text: str, mode: int = 0o600) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    raw = text.encode("utf-8")
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, mode)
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
        stat = Path(f"/proc/{pid}/stat").read_bytes()
        rest = stat[stat.rindex(b")") + 2:].split()
        return rest[0].decode("ascii", "replace"), int(rest[19])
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


def read_ready(fd: int, timeout: float = 30.0) -> tuple[dict, bytes]:
    raw = b""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        wait = max(0.0, deadline - time.monotonic())
        rlist, _wlist, _xlist = select.select([fd], [], [], wait)
        if not rlist:
            break
        try:
            chunk = os.read(fd, 65536)
        except OSError:
            break
        if not chunk:
            break
        raw += chunk
        if b"\n" in raw:
            break
    try:
        os.close(fd)
    except OSError:
        pass
    try:
        doc = json.loads(raw.decode("utf-8").strip().splitlines()[0])
    except Exception:
        doc = {}
    return (doc if isinstance(doc, dict) else {}), raw


def start_local_component(name: str, script: Path, extra_args: list, env: dict,
                          log_path: Path, ready_timeout: float = 30.0) -> dict:
    r_fd, w_fd = os.pipe()
    os.set_inheritable(w_fd, True)
    pid = os.fork()
    if pid == 0:
        try:
            os.close(r_fd)
            os.setsid()
            fd = os.open(log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
            devnull = os.open(os.devnull, os.O_RDONLY)
            os.dup2(devnull, 0)
            os.dup2(fd, 1)
            os.dup2(fd, 2)
            if devnull > 2:
                os.close(devnull)
            if fd > 2:
                os.close(fd)
            os.chdir(str(local_dir))
            argv = [LOCAL_PY, "-B", str(script), *map(str, extra_args),
                    "--ready-fd", str(w_fd)]
            os.execvpe(argv[0], argv, env)
        except BaseException:
            os._exit(127)
    os.close(w_fd)
    ready_doc, raw = read_ready(r_fd, ready_timeout)
    state, ticks = proc_start_ticks(pid)
    ok = (ready_doc.get("ok") is True and ready_doc.get("pid") == pid
          and state not in (None, "Z", "X") and ticks == ready_doc.get("start_ticks")
          and ready_doc.get("record") and Path(str(ready_doc["record"])).is_file())
    if not ok:
        if state not in (None, "Z", "X"):
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
        detail = ready_doc.get("error") if isinstance(ready_doc, dict) else None
        raise SystemExit(
            f"STOP: {name} failed to start: "
            + (detail or raw.decode("utf-8", "replace").strip()[:500] or "no ready message"))
    return ready_doc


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
for key in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY",
            "A4_ALLOCATION_TOKEN"):
    base_env.pop(key, None)
base_env["no_proxy"] = "127.0.0.1,localhost"
base_env["NO_PROXY"] = "127.0.0.1,localhost"
base_env["PYTHONDONTWRITEBYTECODE"] = "1"
proposer_env = base_env.copy()
for key in list(proposer_env):
    if key.startswith("LLAMA_ARG_") or key == "LLAMA_API_KEY":
        proposer_env.pop(key, None)
proposer_env["CUDA_VISIBLE_DEVICES"] = os.environ.get("A4_PROPOSER_CUDA_VISIBLE_DEVICES", "0")
proposer_env["OMP_NUM_THREADS"] = "16"
sidecar_env = base_env.copy()
sidecar_env["CUDA_VISIBLE_DEVICES"] = os.environ.get("A4_SIDECAR_CUDA_VISIBLE_DEVICES", "1")

# Pair-hour allowance and timing; the local watchdog/backstop receive this state.
try:
    sys.path.insert(0, str(root))
    import a4_job as AJ
    used_before = AJ._used_pair_hours()
except SystemExit:
    raise
except Exception as exc:
    raise SystemExit(f"STOP: pair-hours scan refused: {type(exc).__name__}: {exc}") from None
limits = pins.get("limits") or {}
try:
    allowed = float(limits["pair_hours_first"]) + float(limits["pair_hours_retry"])
except (KeyError, TypeError, ValueError):
    raise SystemExit("STOP: pins limits lack pair_hours_first/pair_hours_retry")
if not math.isfinite(allowed) or allowed <= 0:
    raise SystemExit("STOP: allowed pair-hours is not positive and finite")
try:
    margin = float(os.environ.get("A4_WATCHDOG_MARGIN_SECONDS", "600"))
    job_grace = float(os.environ.get("A4_WATCHDOG_GRACE_SECONDS", "30"))
    service_grace = float(os.environ.get("A4_WATCHDOG_SERVICE_GRACE_SECONDS", "60"))
    job_kill_wait = float(os.environ.get("A4_WATCHDOG_JOB_KILL_WAIT_SECONDS", "15"))
    service_kill_wait = float(os.environ.get("A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS", "15"))
    copy_timeout = float(os.environ.get("A4_WATCHDOG_COPY_TIMEOUT_SECONDS", "10"))
except ValueError as exc:
    raise SystemExit(f"STOP: watchdog timing variable invalid: {exc}") from None
for value, name in ((margin, "margin"), (job_grace, "job grace"), (service_grace, "service grace"),
                    (job_kill_wait, "job kill wait"), (service_kill_wait, "service kill wait"),
                    (copy_timeout, "copy timeout")):
    if not math.isfinite(value) or value < 0:
        raise SystemExit(f"STOP: watchdog {name} is invalid")
if job_grace <= 0 or service_grace <= 0:
    raise SystemExit("STOP: watchdog grace values must be positive")
# Keep the per-step time limits inside the reserved margin (default sum 130 s < 600 s).
if margin > 0:
    job_grace = min(job_grace, 0.30 * margin)
    job_kill_wait = min(job_kill_wait, 0.10 * margin)
    service_grace = min(service_grace, 0.30 * margin)
    service_kill_wait = min(service_kill_wait, 0.10 * margin)
    copy_timeout = min(copy_timeout, 0.20 * margin)
remaining = (allowed - used_before) * 3600.0 - margin
if remaining <= 0:
    write_json_atomic(root / "pair-hours-limit.json", {
        "schema": "paperb_a4_pair_hours_limit/v1",
        "task": "compute/20261217-30",
        "status": "refused_at_start_no_remaining_after_margin",
        "triggered_utc": utc(),
        "used_before_hours": used_before,
        "allowed_pair_hours": allowed,
        "margin_seconds": margin,
        "remaining_seconds_at_start": remaining,
    })
    raise SystemExit("STOP: pair-hours watchdog refused: no remaining pair-hours after the shutdown margin")

local_base = None
for candidate in ("/dev/shm", "/tmp"):
    if os.path.isdir(candidate) and os.access(candidate, os.W_OK):
        local_base = candidate
        break
if local_base is None:
    raise SystemExit("STOP: no local disk directory (/dev/shm or /tmp) is writable")
local_dir = Path(tempfile.mkdtemp(prefix="pbc-a4-wd-", dir=local_base))
os.chmod(local_dir, 0o700)
local_files = {}
for src_name, dst_name in (
        ("pair_hours_watchdog.py", "pair_hours_watchdog.py"),
        ("allocation_backstop.py", "allocation_backstop.py"),
        ("allocation_common.py", "allocation_common.py")):
    src = root / "scripts" / src_name
    if not src.is_file():
        raise SystemExit(f"STOP: local allocation script missing: {src}")
    raw = src.read_bytes()
    dst = local_dir / dst_name
    fd = os.open(dst, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    try:
        os.write(fd, raw)
        os.fsync(fd)
    finally:
        os.close(fd)
    local_files[dst_name] = hashlib.sha256(raw).hexdigest()
# Copy the helper/interpreter needs (a4_job.py) into the local directory too.
helper_src = root / "a4_job.py"
if not helper_src.is_file():
    raise SystemExit(f"STOP: a4_job.py missing: {helper_src}")
helper_raw = helper_src.read_bytes()
fd = os.open(local_dir / "a4_job.py", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
try:
    os.write(fd, helper_raw)
    os.fsync(fd)
finally:
    os.close(fd)
local_files["a4_job.py"] = hashlib.sha256(helper_raw).hexdigest()

token = os.urandom(32).hex()
started_epoch = time.time()
allocation_end_epoch = started_epoch + max(0.0, (allowed - used_before) * 3600.0)
deadline_epoch = allocation_end_epoch - margin
state_path = local_dir / "allocation.json"
heartbeat_path = local_dir / "watchdog-heartbeat.json"
state = {
    "schema": "paperb_a4_allocation/v1",
    "root": str(root), "host": socket.gethostname(), "uid": os.getuid(),
    "token": token, "local_dir": str(local_dir),
    "created_utc": utc(), "created_epoch": started_epoch,
    "started_epoch": started_epoch, "started_utc": utc(started_epoch),
    "used_before_hours": used_before, "allowed_pair_hours": allowed,
    "margin_seconds": margin, "remaining_seconds": deadline_epoch - started_epoch,
    "allocation_end_epoch": allocation_end_epoch, "deadline_epoch": deadline_epoch,
    "heartbeat_path": str(heartbeat_path),
    "local_interpreter": local_interpreter,
    "local_files": local_files,
    "config": {
        "job_grace_seconds": job_grace,
        "service_grace_seconds": service_grace,
        "job_kill_wait_seconds": job_kill_wait,
        "service_kill_wait_seconds": service_kill_wait,
        "copy_timeout_seconds": copy_timeout,
    },
    "watchdog": {}, "backstop": {}, "services": [],
}
write_json_atomic(state_path, state)

service_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
log_dir.mkdir(parents=True, exist_ok=True, mode=0o700)

watchdog_ready = start_local_component(
    "pair-hours watchdog", local_dir / "pair_hours_watchdog.py",
    ["--root", str(root), "--pins", str(root / "pins-full.json"),
     "--local-dir", str(local_dir), "--state", str(state_path)],
    base_env, log_dir / "watchdog.log")
state["watchdog"] = {
    "pid": watchdog_ready["pid"], "start_ticks": watchdog_ready["start_ticks"],
    "record": watchdog_ready.get("record"), "started_utc": watchdog_ready.get("started_utc"),
    "deadline_utc": watchdog_ready.get("deadline_utc"),
    "local_dir": str(local_dir), "state_path": str(state_path),
}
write_json_atomic(state_path, state)

backstop_ready = start_local_component(
    "allocation backstop", local_dir / "allocation_backstop.py",
    ["--root", str(root), "--local-dir", str(local_dir), "--state", str(state_path)],
    base_env, log_dir / "backstop.log")
state["backstop"] = {
    "pid": backstop_ready["pid"], "start_ticks": backstop_ready["start_ticks"],
    "record": backstop_ready.get("record"), "started_utc": backstop_ready.get("started_utc"),
}
write_json_atomic(state_path, state)

sidecar_env["A4_ALLOCATION_TOKEN"] = token
proposer_env["A4_ALLOCATION_TOKEN"] = token

spawned = []
try:
    for service, argv, env in (("sidecar", sidecar_argv, sidecar_env),
                               ("proposer", proposer_argv, proposer_env)):
        pid, release_fd = spawn_blocked(argv, env, log_dir / f"{service}.log")
        state_now, ticks = proc_start_ticks(pid)
        if state_now is None or state_now in ("Z", "X") or ticks is None:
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
    state["services"] = [
        {"service": item["service"], "pid": item["pid"],
         "start_ticks": item["start_ticks"], "start_record": item["record"]}
        for item in spawned
    ]
    write_json_atomic(state_path, state)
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

write_text_atomic(root / "allocation-token", token + "\n", mode=0o600)

print(json.dumps({
    "status": "started",
    "host": socket.gethostname(),
    "watchdog": {k: v for k, v in watchdog_ready.items() if k != "ok"},
    "backstop": {k: v for k, v in backstop_ready.items() if k != "ok"},
    "services": [{k: v for k, v in item.items() if k != "release_fd"} for item in spawned],
    "sidecar_health": sidecar_health_doc,
    "proposer_health": proposer_health_doc,
    "local_dir": str(local_dir),
    "state_path": str(state_path),
    "allocation_end_epoch": allocation_end_epoch,
    "deadline_epoch": deadline_epoch,
}, indent=1, sort_keys=True))
PY
