#!/usr/bin/env python3
"""Planted cases for compute/20261217-39 point 4 (pair-hours token scan states).

Synthetic root only, on Linux (/proc).  Against the old scripts a failed /proc
listing becomes empty, an unreadable own environ becomes absent, a detached
worker survives a clean backstop shutdown, and a watchdog records a clean end
while an unknown token process remains.
"""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
STAGE = BASE / "stage"
PY = sys.executable
WORK = BASE / "p4-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)

FAKE_SVC = r'''
import http.server, signal, sys
port = int(sys.argv[1]); ignore = (sys.argv[2] == "ignore")
if ignore:
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b = b'{"ok": true, "digest": "test-digest"}'
        self.send_response(200)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
'''

results = {}


def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""), flush=True)


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")


def read_json(path):
    return json.loads(Path(path).read_text())


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def make_root(name):
    root = WORK / name
    root.mkdir(parents=True)
    for sub in ("service-records", "lease-records", "scripts"):
        (root / sub).mkdir(parents=True)
    for src in list((STAGE / "scripts").glob("*")):
        if src.is_file():
            target = root / "scripts" / src.name
            shutil.copy2(src, target)
            target.chmod(0o755)
    shutil.copy2(STAGE / "a4_job.py", root / "a4_job.py")
    (root / "fake_svc.py").write_text(FAKE_SVC)
    pp, sp = free_port(), free_port()
    while sp == pp:
        sp = free_port()
    pins = {
        "limits": {"pair_hours_first": 60 / 3600.0, "pair_hours_retry": 0.0},
        "runtime": {
            "proposer_service_argv": [PY, str(root / "fake_svc.py"), str(pp), "normal"],
            "sidecar_service_argv": [PY, str(root / "fake_svc.py"), str(sp), "normal"],
            "proposer_health_url": f"http://127.0.0.1:{pp}/health",
            "sidecar_health_url": f"http://127.0.0.1:{sp}/health",
        },
        "a4_pins": {"sidecar": {"url": f"http://127.0.0.1:{sp}"}},
    }
    write_json(root / "pins-full.json", pins)
    return root


def patch_faults(common_path: Path) -> None:
    txt = common_path.read_text()
    old_line = '        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()\n'
    new_line = (
        '        _unf = os.environ.get("A4_TEST_UNREADABLE_PID_FILE")\n'
        '        _un = os.environ.get("A4_TEST_UNREADABLE_PID")\n'
        '        if _unf and os.path.isfile(_unf):\n'
        '            try: _un = open(_unf).read().strip()\n'
        '            except OSError: _un = None\n'
        '        if _un and str(int(pid)) == str(_un):\n'
        '            raise PermissionError("injected unreadable environ")\n'
        '        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()\n'
    )
    if old_line not in txt:
        raise RuntimeError("environ anchor missing")
    txt = txt.replace(old_line, new_line, 1)
    old_entries = '        entries = list(Path("/proc").iterdir())\n'
    new_entries = (
        '        _mk = os.environ.get("A4_TEST_FAIL_LISTING_MARKER")\n'
        '        if _mk and os.path.isfile(_mk):\n'
        '            try: os.unlink(_mk)\n'
        '            except OSError: pass\n'
        '            raise OSError("injected failed proc listing")\n'
        '        entries = list(Path("/proc").iterdir())\n'
    )
    if old_entries not in txt:
        raise RuntimeError("listing anchor missing")
    txt = txt.replace(old_entries, new_entries, 1)
    common_path.write_text(txt)


def base_env(extra=None):
    env = os.environ.copy()
    env.update({
        "A4_WATCHDOG_MARGIN_SECONDS": "3.0",
        "A4_WATCHDOG_GRACE_SECONDS": "0.6",
        "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.6",
        "A4_WATCHDOG_JOB_KILL_WAIT_SECONDS": "0.3",
        "A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS": "0.3",
        "A4_WATCHDOG_COPY_TIMEOUT_SECONDS": "0.6",
        "A4_BACKSTOP_STALE_SECONDS": "1.0",
        "A4_BACKSTOP_KILL_WAIT_SECONDS": "3",
        "A4_BACKSTOP_POLL_SECONDS": "0.05",
        "A4_BACKSTOP_SCAN_TIMEOUT_SECONDS": "1.0",
        "A4_BACKSTOP_REFRESH_SECONDS": "3.0",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    if extra:
        env.update(extra)
    return env


def run_daemon(root, env):
    p = subprocess.run(["bash", str(root / "scripts/start_services.sh")], env=env,
                       capture_output=True, text=True, timeout=20)
    if p.returncode != 0:
        raise RuntimeError(f"start_services failed rc={p.returncode}\nOUT={p.stdout}\nERR={p.stderr}")
    return json.loads(p.stdout)


def load_common(root):
    path = root / "scripts" / "allocation_common.py"
    spec = importlib.util.spec_from_file_location(f"C_{root.name}", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def alive(pid):
    try:
        Path(f"/proc/{int(pid)}").stat()
        st = Path(f"/proc/{int(pid)}/stat").read_text()
        state = st[st.rindex(")") + 2:].split()[0]
        return state not in ("Z", "X")
    except Exception:
        return False


def wait_for(pred, timeout=20, interval=0.1):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(interval)
    return False


def cleanup(root, pids=()):
    for pid in pids:
        if pid:
            try:
                os.kill(int(pid), signal.SIGKILL)
            except OSError:
                pass
    if (root / "scripts" / "stop_services.sh").is_file():
        try:
            subprocess.run(["bash", str(root / "scripts" / "stop_services.sh")],
                           env=base_env(), capture_output=True, text=True, timeout=5)
        except Exception:
            pass
    try:
        tok = (root / "allocation-token").read_text().strip()
        for entry in Path("/proc").iterdir():
            if not entry.name.isdigit():
                continue
            pid = int(entry.name)
            if pid == os.getpid():
                continue
            try:
                raw = Path(f"/proc/{pid}/environ").read_bytes()
            except OSError:
                continue
            if ("A4_ALLOCATION_TOKEN=" + tok).encode() in raw.split(b"\0"):
                try:
                    os.kill(pid, signal.SIGKILL)
                except OSError:
                    pass
    except Exception:
        pass


def token_procs(root, C):
    token = (root / "allocation-token").read_text().strip()
    res = C.token_processes(token, uid=os.getuid())
    if isinstance(res, dict) and "procs" in res:
        return res["procs"]
    return res


# ------------------------------------------------------------------ unit: tri-state scan
root_u = make_root("unit")
patch_faults(root_u / "scripts" / "allocation_common.py")
C = load_common(root_u)
token = "t" * 48

marker = WORK / "fail-list-once.marker"
marker.write_text("1")
os.environ["A4_TEST_FAIL_LISTING_MARKER"] = str(marker)
res = C.token_processes(token, uid=os.getuid())
os.environ.pop("A4_TEST_FAIL_LISTING_MARKER", None)
if marker.exists():
    marker.unlink()
if isinstance(res, dict) and "state" in res:
    check("failed_proc_listing_is_unknown",
          res.get("state") == "unknown" and res.get("procs") == {},
          res)
else:
    check("failed_proc_listing_is_unknown", False, {"old_return": res})

sleeper = subprocess.Popen([PY, "-B", "-c", "import time; time.sleep(60)"])
try:
    pidf = WORK / "unreadable.pid"
    pidf.write_text(str(sleeper.pid))
    os.environ["A4_TEST_UNREADABLE_PID_FILE"] = str(pidf)
    res2 = C.token_processes(token, uid=os.getuid())
    os.environ.pop("A4_TEST_UNREADABLE_PID_FILE", None)
    if isinstance(res2, dict) and "state" in res2:
        unknown_pids = [int(u.get("pid")) for u in (res2.get("unknown") or []) if isinstance(u, dict)]
        check("unreadable_own_environ_is_unknown",
              res2.get("state") == "unknown" and sleeper.pid in unknown_pids
              and sleeper.pid not in (res2.get("procs") or {}),
              {"pid": sleeper.pid, "unknown": res2.get("unknown"), "state": res2.get("state")})
    else:
        check("unreadable_own_environ_is_unknown", False, {"old_return": res2})
finally:
    try:
        sleeper.kill()
    except Exception:
        pass

# ------------------------------------------------------------------ helper: spawn a group with parent P and child B
def spawn_parent_child(token_value):
    """P: token holder in its own session (visible to refresh, killed as known).
    B: detached child in P's session/pgrp, spawned later, unreadable environ."""
    code = r'''
import os, subprocess, sys, time
token = sys.argv[1]
child_code = "import time; time.sleep(120)"
child = subprocess.Popen([sys.executable, "-B", "-c", child_code],
                         env={**os.environ, "A4_ALLOCATION_TOKEN": token})
print(child.pid, flush=True)
time.sleep(120)
'''
    p = subprocess.Popen([PY, "-B", "-c", code, token_value],
                         env={**os.environ, "A4_ALLOCATION_TOKEN": token_value},
                         stdout=subprocess.PIPE, text=True)
    line = p.stdout.readline().strip()
    return p, int(line)


# ------------------------------------------------------------------ integration 1: linked unknown killed/knows
for case_name, detach_own_session in (("linked_unknown_ends", False),
                                       ("unlinked_unknown_no_clean_close", True)):
    print("STAGE case", case_name, flush=True)
    root = make_root(case_name)
    patch_faults(root / "scripts" / "allocation_common.py")
    fail_marker = root / "fail-list-once.marker"
    pidf = root / "unreadable.pid"
    readyf = root / "child-ready.txt"
    env = base_env({"A4_TEST_FAIL_LISTING_MARKER": str(fail_marker),
                    "A4_TEST_UNREADABLE_PID_FILE": str(pidf),
                    "A4_TEST_CHILD_READY_FILE": str(readyf),
                    "A4_BACKSTOP_REFRESH_SECONDS": "3.0"})
    p_parent = p_child = None
    child_pid = None
    try:
        out = run_daemon(root, env)
        print("STAGE started", case_name, flush=True)
        token_actual = (root / "allocation-token").read_text().strip()
        # start parent token process, wait for a backstop refresh to record it
        p_parent = subprocess.Popen([PY, "-B", "-c",
            "import os,sys,time\n"
            "os.setsid()\n"
            "child = None\n"
            "def spawn():\n"
            "  import subprocess\n"
            "  return subprocess.Popen([sys.executable, '-B', '-c', 'import os,time; os.setpgid(0,0); open(os.environ[\"A4_TEST_CHILD_READY_FILE\"],\"w\").write(str(os.getpid())); time.sleep(120)'],"
            " env={**os.environ, 'A4_ALLOCATION_TOKEN': os.environ['A4_ALLOCATION_TOKEN']})\n"
            "print(os.getpid(), flush=True)\n"
            "import json\n"
            "while True:\n"
            "  line = sys.stdin.readline().strip()\n"
            "  if line == 'spawn':\n"
            "    c = spawn(); print(c.pid, flush=True)\n"
            "  time.sleep(0.1)\n"],
            env={**os.environ, "A4_ALLOCATION_TOKEN": token_actual,
                 "A4_TEST_CHILD_READY_FILE": str(readyf)},
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        parent_pid = int(p_parent.stdout.readline().strip())
        time.sleep(3.5)  # refresh interval 3s; P becomes known
        p_parent.stdin.write("spawn\n"); p_parent.stdin.flush()
        child_pid = int(p_parent.stdout.readline().strip())
        if not wait_for(lambda: readyf.is_file(), timeout=5):
            raise RuntimeError("child did not signal setpgid readiness")
        readyf.unlink()
        if detach_own_session:
            # make the child unlinked from P's session/group: ask it to setsid via a wrapper
            # kill this child and spawn a standalone own-session token process instead
            try:
                os.kill(child_pid, signal.SIGKILL)
            except OSError:
                pass
            p_child = subprocess.Popen([PY, "-B", "-c",
                "import os,time; os.setsid(); time.sleep(120)"],
                env={**os.environ, "A4_ALLOCATION_TOKEN": token_actual})
            child_pid = p_child.pid
        else:
            p_child = None
        pidf.write_text(str(child_pid))
        fail_marker.write_text("1")
        # kill watchdog and let backstop trigger on stale heartbeat
        os.kill(out["watchdog"]["pid"], signal.SIGKILL)
        limit = root / "pair-hours-limit.json"
        ok_wait = wait_for(lambda: limit.is_file(), timeout=10)
        print("STAGE limit", case_name, ok_wait, flush=True)
        doc = read_json(limit) if ok_wait else {}
        time.sleep(0.5)
        services_gone = all(not alive(x["pid"]) for x in out["services"])
        child_dead = not alive(child_pid)
        if case_name == "linked_unknown_ends":
            check("linked_unknown_status_clean_or_survivors",
                  ok_wait and doc.get("status") == "limit_enforced",
                  {"status": doc.get("status"), "trigger": doc.get("trigger"),
                   "survivors": doc.get("survivors")})
            check("linked_unknown_child_dead_within_reserve",
                  child_dead and services_gone,
                  {"child_alive": alive(child_pid), "services_gone": services_gone})
        else:
            check("unlinked_unknown_not_clean_status",
                  ok_wait and doc.get("status") == "survivors",
                  {"status": doc.get("status"), "trigger": doc.get("trigger"),
                   "survivors": doc.get("survivors")})
            check("unlinked_unknown_child_not_killed_only_for_unknown",
                  not child_dead, {"child_alive": alive(child_pid)})
    except Exception as exc:
        check(case_name + "_exception", False, repr(exc))
    finally:
        for proc in (p_child, p_parent):
            if proc is not None:
                try:
                    proc.kill()
                except Exception:
                    pass
        print("STAGE cleanup", case_name, flush=True)
        cleanup(root, [getattr(p_parent, "pid", 0), getattr(p_child, "pid", 0), child_pid or 0])
        print("STAGE cleaned", case_name, flush=True)

# ------------------------------------------------------------------ integration 2: watchdog unknown not clean
root_w = make_root("watchdog_unknown")
patch_faults(root_w / "scripts" / "allocation_common.py")
pidf_w = root_w / "unreadable.pid"
env_w = base_env({"A4_TEST_UNREADABLE_PID_FILE": str(pidf_w),
                  "A4_WATCHDOG_MARGIN_SECONDS": "4.0",
                  "A4_WATCHDOG_GRACE_SECONDS": "0.6",
                  "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.6"})
pins = read_json(root_w / "pins-full.json")
pins["limits"]["pair_hours_first"] = (10.0) / 3600.0
write_json(root_w / "pins-full.json", pins)
worker = None
try:
    out_w = run_daemon(root_w, env_w)
    token_w = (root_w / "allocation-token").read_text().strip()
    worker = subprocess.Popen([PY, "-B", "-c",
        "import os,time; os.setsid(); time.sleep(120)"],
        env={**os.environ, "A4_ALLOCATION_TOKEN": token_w})
    pidf_w.write_text(str(worker.pid))
    limit = root_w / "pair-hours-limit.json"
    ok_wait = wait_for(lambda: limit.is_file(), timeout=20)
    doc_w = read_json(limit) if ok_wait else {}
    check("watchdog_unknown_not_clean",
          ok_wait and doc_w.get("status") != "limit_enforced",
          {"status": doc_w.get("status"), "triggered_by": doc_w.get("triggered_by"),
           "survivors": doc_w.get("survivors")})
    check("watchdog_unknown_process_not_killed_only_for_unknown",
          worker.poll() is None, {"worker_alive": worker.poll() is None})
except Exception as exc:
    check("watchdog_unknown_exception", False, repr(exc))
finally:
    if worker is not None:
        try:
            worker.kill()
        except Exception:
            pass
    cleanup(root_w, [getattr(worker, "pid", 0)])

print(json.dumps({"ok": all(v["ok"] for v in results.values()), "checks": results},
                 indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
