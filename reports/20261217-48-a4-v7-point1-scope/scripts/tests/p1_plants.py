#!/usr/bin/env python3
"""§4A compute/20261217-48 point 1 plants on deepthought2 (synthetic roots only).

Tests the kernel allocation scope on a staging copy of the root scripts:
  (a) job-script scope: watchdog and backstop killed, detached worker alive,
      all metadata reads failing for our scripts; gone before allocation end.
  (b) the same with the detached worker started from the services script.
  (c) scope refused when no time is left.
  (d) normal start, first pair, stop: exit codes, output and records, no scope left.
Also checks /proc stat bytes parsing and that the scope record is ignored by the
pair-hours scan.  No production root, real model, service or seed is touched.
"""
from __future__ import annotations

import hashlib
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

STAGE = Path(os.environ.get("A4_P1_STAGE", "/var/tmp/pbc-20261217-48-staging"))
STAGE_SCRIPTS = STAGE / "scripts"
WORK = Path(os.environ.get("A4_P1_WORK", "/var/tmp/pbc-20261217-48-p1-work-a1"))
PY = sys.executable
UID = os.getuid()

FAKE_SVC = r'''
import http.server, json, os, signal, subprocess, sys, time
port = int(sys.argv[1])
mode = sys.argv[2]
pid_file = sys.argv[3] if len(sys.argv) > 3 else ""
hb_file = sys.argv[4] if len(sys.argv) > 4 else ""
worker_code = r"""
import json, os, signal, sys, time
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
    signal.signal(s, signal.SIG_IGN)
os.setsid()
pidf, hb = sys.argv[1], sys.argv[2]
T = os.environ.get("A4_ALLOCATION_TOKEN", "")
with open(pidf, "w") as f:
    f.write(str(os.getpid()))
while True:
    with open(hb, "w") as f:
        f.write(json.dumps({"epoch": time.time(), "pid": os.getpid(), "token_len": len(T)}))
    time.sleep(0.05)
"""
if mode == "spawn":
    env = os.environ.copy()
    p = subprocess.Popen([sys.executable, "-B", "-c", worker_code, pid_file, hb_file],
                         env=env, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=False)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b = b'{"ok": true, "digest": "test-digest"}'
        self.send_response(200); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
'''

STUB_LEASE_RUNNER = r'''#!/usr/bin/env python3
import json, os, signal, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parent
unit = os.environ.get("A4_SCOPE_UNIT", "")
cg = Path("/proc/self/cgroup").read_bytes().decode("utf-8", "replace").splitlines()
ok = bool(unit) and any((l.split(":", 2)[2] if l.count(":") >= 2 else "").endswith("/" + unit)
                        for l in cg)
print(json.dumps({"stub_lease_runner": True, "argv": sys.argv[1:], "scope_unit": unit,
                  "cgroup_ok": ok, "token_present": bool(os.environ.get("A4_ALLOCATION_TOKEN"))},
                 sort_keys=True), flush=True)
if not ok:
    raise SystemExit(2)
if os.environ.get("A4_TEST_SPAWN_WORKER") == "1":
    pidf = Path(os.environ["A4_TEST_WORKER_PID_FILE"])
    hb = Path(os.environ["A4_TEST_WORKER_HEARTBEAT"])
    worker_code = r"""
import json, os, signal, sys, time
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
    signal.signal(s, signal.SIG_IGN)
os.setsid()
pidf, hb = sys.argv[1], sys.argv[2]
with open(pidf, "w") as f:
    f.write(str(os.getpid()))
while True:
    with open(hb, "w") as f:
        f.write(json.dumps({"epoch": time.time(), "pid": os.getpid()}))
    time.sleep(0.05)
"""
    subprocess.Popen([sys.executable, "-B", "-c", worker_code, str(pidf), str(hb)],
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                     stderr=subprocess.DEVNULL)
    time.sleep(60)
raise SystemExit(0)
'''

FAULT_HELPER = '''

def _test_fault(pid, kind="all"):
    try:
        pid = int(pid)
    except Exception:
        return False
    pf = os.environ.get("A4_TEST_FAULT_PIDS")
    if not pf or not os.path.isfile(pf):
        return False
    try:
        targets = {int(x) for x in open(pf).read().split()}
    except Exception:
        return False
    return pid in targets
'''


def utc(epoch=None):
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() if epoch is None else epoch))


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def read_json(path):
    return json.loads(Path(path).read_text())


def check(results, name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" {detail}"), flush=True)


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def patch_common(path: Path) -> None:
    txt = path.read_text()
    anchor = 'LOCAL_INTERPRETER = "/usr/bin/python3"\n'
    if anchor not in txt:
        raise RuntimeError("allocation_common anchor missing")
    txt = txt.replace(anchor, anchor + FAULT_HELPER, 1)
    old = '        stat = Path(f"/proc/{pid}/stat").read_bytes()\n'
    if old not in txt:
        raise RuntimeError("proc_stat bytes anchor missing")
    txt = txt.replace(old, '        if _test_fault(pid, "stat"):\n'
                          '            return {"status": "unknown", "info": None, "reason": "injected_unreadable_stat"}\n' + old, 1)
    old = '        owner = os.stat(f"/proc/{pid}").st_uid\n'
    if old not in txt:
        raise RuntimeError("owner anchor missing")
    txt = txt.replace(old, '        if _test_fault(pid, "owner"):\n'
                          '            return "unknown"\n' + old, 1)
    old = '        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()\n'
    if old not in txt:
        raise RuntimeError("environ anchor missing")
    txt = txt.replace(old, '        if _test_fault(int(pid), "environ"):\n'
                          '            return "unknown"\n' + old, 1)
    path.write_text(txt)


def make_root(name, allowed_seconds, *, proposer_mode="normal", proposer_pid_file="",
              proposer_hb="", patch_fault=False, stub_lease=False):
    root = WORK / name
    if root.exists():
        raise RuntimeError(f"work root already exists: {root}")
    root.mkdir(parents=True)
    for sub in ("scripts", "service-records", "lease-records", "clientdeps"):
        (root / sub).mkdir(parents=True)
    for src in sorted(STAGE_SCRIPTS.iterdir()):
        if src.is_file():
            target = root / "scripts" / src.name
            shutil.copy2(src, target); target.chmod(0o755)
    shutil.copy2(STAGE / "a4_job.py", root / "a4_job.py")
    if patch_fault:
        patch_common(root / "scripts" / "allocation_common.py")
    (root / "fake_svc.py").write_text(FAKE_SVC)
    if stub_lease:
        (root / "lease_runner.py").write_text(STUB_LEASE_RUNNER)
        (root / "lease_runner.py").chmod(0o755)
        (root / "launch_wrapper.py").write_text("#!/usr/bin/env python3\nimport sys\nprint('stub launch_wrapper', sys.argv[1:])\n")
        (root / "launch_wrapper.py").chmod(0o755)
    pp, sp = free_port(), free_port()
    while sp == pp:
        sp = free_port()
    prop_argv = [PY, str(root / "fake_svc.py"), str(pp), proposer_mode]
    if proposer_mode == "spawn":
        prop_argv.extend([proposer_pid_file, proposer_hb])
    pins = {
        "limits": {"pair_hours_first": float(allowed_seconds) / 3600.0,
                   "pair_hours_retry": 0.0},
        "runtime": {
            "proposer_service_argv": prop_argv,
            "sidecar_service_argv": [PY, str(root / "fake_svc.py"), str(sp), "normal"],
            "proposer_health_url": f"http://127.0.0.1:{pp}/health",
            "sidecar_health_url": f"http://127.0.0.1:{sp}/health",
        },
        "a4_pins": {"sidecar": {"url": f"http://127.0.0.1:{sp}"}},
    }
    write_json(root / "pins-full.json", pins)
    write_json(root / "pins-first-pair.json", pins)
    write_json(root / "observed.json", {"lease": False, "model": "test", "proposer_model": "test"})
    (root / "clientdeps" / "dummy.txt").write_text("test\n")
    (root / "clientdeps.sha256").write_text(
        hashlib.sha256(b"test\n").hexdigest() + "  clientdeps/dummy.txt\n")
    (root / "a4_start_check.py").write_text("print('stub start check')\n")
    return root


def base_env(margin, extra=None):
    env = os.environ.copy()
    env.update({
        "A4_WATCHDOG_MARGIN_SECONDS": str(margin),
        "A4_WATCHDOG_GRACE_SECONDS": "0.6",
        "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.6",
        "A4_WATCHDOG_JOB_KILL_WAIT_SECONDS": "0.2",
        "A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS": "0.2",
        "A4_WATCHDOG_COPY_TIMEOUT_SECONDS": "0.4",
        "A4_BACKSTOP_STALE_SECONDS": "1.0",
        "A4_BACKSTOP_KILL_WAIT_SECONDS": "0.6",
        "A4_BACKSTOP_POLL_SECONDS": "0.05",
        "A4_BACKSTOP_SCAN_TIMEOUT_SECONDS": "1.0",
        "A4_BACKSTOP_REFRESH_SECONDS": "3600",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    if extra:
        env.update(extra)
    return env


def run_script(name, root, script, args=(), env_extra=None, timeout=30, expect_rc=0):
    if env_extra is None:
        env = base_env(4.0)
    elif isinstance(env_extra, dict) and set(env_extra) <= {"margin"} and "margin" in env_extra:
        env = base_env(float(env_extra["margin"]))
    else:
        env = dict(env_extra).copy()
    cmd = ["bash", str(root / "scripts" / script), *[str(a) for a in args]]
    t0 = time.monotonic()
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
    (WORK / "logs").mkdir(exist_ok=True)
    (WORK / "logs" / f"{name}.out").write_text(p.stdout)
    (WORK / "logs" / f"{name}.err").write_text(p.stderr)
    write_json(WORK / "logs" / f"{name}.rc.json",
               {"cmd": cmd, "rc": p.returncode, "elapsed_s": round(time.monotonic() - t0, 3)})
    return p


def proc_alive(pid):
    try:
        raw = Path(f"/proc/{int(pid)}/stat").read_bytes()
        state = raw[raw.rindex(b")") + 2:].split()[0].decode()
        return state not in ("Z", "X")
    except Exception:
        return False


def wait_for(pred, timeout=20, interval=0.05):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred():
            return True
        time.sleep(interval)
    return False


def scope_records(root):
    out = []
    for p in sorted((root / "lease-records").glob("allocation-scope-*.json")):
        try:
            out.append((p, read_json(p)))
        except Exception:
            pass
    return out


def scope_record_for(root, script_name):
    rows = [(p, d) for p, d in scope_records(root) if str(d.get("script", "")).endswith("/" + script_name)]
    return rows[-1] if rows else (None, None)


def cgroup_has_unit(pid, unit):
    try:
        lines = Path(f"/proc/{int(pid)}/cgroup").read_bytes().decode("utf-8", "replace").splitlines()
    except OSError:
        return False
    for line in lines:
        parts = line.split(":", 2)
        path = parts[2] if len(parts) == 3 else ""
        if path == unit or path == "/" + unit or path.endswith("/" + unit):
            return True
    return False


def unit_active(unit):
    p = subprocess.run(["systemctl", "--user", "is-active", unit],
                       capture_output=True, text=True)
    return p.stdout.strip()


def token_processes(token):
    out = []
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
        if ("A4_ALLOCATION_TOKEN=" + token).encode() in raw.split(b"\0"):
            out.append(pid)
    return out


def cleanup(root, pids=()):
    for pid in pids:
        try:
            os.kill(int(pid), signal.SIGKILL)
        except OSError:
            pass
    try:
        tok = (root / "allocation-token").read_text().strip()
        for pid in token_processes(tok):
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
    except Exception:
        pass
    # stop any transient scopes recorded under this root
    for _p, doc in scope_records(root):
        unit = doc.get("unit")
        if unit:
            for cmd in (["systemctl", "--user", "stop", unit],
                        ["systemctl", "--user", "reset-failed", unit]):
                try:
                    subprocess.run(cmd, capture_output=True, text=True, timeout=5)
                except Exception:
                    pass


def load_common(root):
    spec = importlib.util.spec_from_file_location(f"C_{root.name}", root / "scripts" / "allocation_common.py")
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def run_all():
    WORK.mkdir(parents=True, exist_ok=True)
    results = {}
    started_utc = utc()
    failures = []

    def chk(name, cond, detail=None):
        check(results, name, cond, detail)
        if not cond:
            failures.append(name)

    # ---------------------------------------------------------- /proc stat bytes
    weird = subprocess.Popen([PY, "-B", "-c", "import time; time.sleep(30)"])
    try:
        # rename the process name to a string with a non-UTF8 byte is not permitted
        # from Python after exec; instead verify the parser handles bytes on a real process
        # and that a process-name byte sequence with a cut character cannot raise.
        C = load_common(make_root("stat_bytes", 60.0))
        st = C.proc_stat(weird.pid)
        chk("proc_stat_bytes_present", st.get("status") == "present" and st["info"]["state"] not in ("Z", "X"), st)
    finally:
        weird.kill()

    # ---------------------------------------------------------- (c) scope refused, no time left
    root_c = make_root("c_no_time", 1.0)
    env_c = base_env(4.0)
    p = run_script("c_start_services", root_c, "start_services.sh", env_extra=env_c, timeout=15, expect_rc=None)
    chk("c_scope_refused_rc", p.returncode != 0, {"rc": p.returncode, "stderr": p.stderr[-300:]})
    chk("c_scope_refused_stop_text", "no time left above the cutoff" in p.stderr, p.stderr[-300:])
    chk("c_scope_refused_no_start",
        not (root_c / "allocation-token").exists()
        and not list((root_c / "service-records").glob("*.json"))
        and not scope_records(root_c),
        {"token": (root_c / "allocation-token").exists(),
         "service_records": len(list((root_c / "service-records").glob("*.json"))),
         "scope_records": len(scope_records(root_c))})
    p2 = run_script("c_start_first_pair", root_c, "start_first_pair.sh", ["test-job-c"],
                    env_extra=base_env(4.0), timeout=15, expect_rc=None)
    chk("c_first_pair_scope_refused", p2.returncode != 0 and "no time left above the cutoff" in p2.stderr,
        {"rc": p2.returncode, "stderr": p2.stderr[-300:]})

    # ---------------------------------------------------------- (d) normal start, first pair, stop
    root_d = make_root("d_normal", 120.0, stub_lease=True)
    env_d = base_env(4.0)
    p = run_script("d_start_services", root_d, "start_services.sh", env_extra=env_d, timeout=25)
    chk("d_start_services_rc", p.returncode == 0, {"rc": p.returncode, "stderr": p.stderr[-400:]})
    doc = {}
    try:
        doc = json.loads(p.stdout)
    except Exception:
        pass
    chk("d_start_services_output", doc.get("status") == "started" and len(doc.get("services", [])) == 2
        and doc.get("watchdog") and doc.get("backstop"),
        {"status": doc.get("status"), "services": len(doc.get("services", [])),
         "stdout_tail": p.stdout[-300:]})
    rec_path_d, rec_d = scope_record_for(root_d, "start_services.sh")
    chk("d_services_scope_record",
        rec_d is not None and rec_d.get("unit", "").endswith(".scope")
        and isinstance(rec_d.get("seconds"), (int, float)) and rec_d["seconds"] > 0
        and isinstance(rec_d.get("started_utc"), str),
        rec_d)
    pids_d = [x["pid"] for x in doc.get("services", [])]
    if doc.get("watchdog"):
        pids_d.append(doc["watchdog"]["pid"])
    if doc.get("backstop"):
        pids_d.append(doc["backstop"]["pid"])
    chk("d_all_processes_in_scope",
        bool(doc.get("services")) and all(cgroup_has_unit(pid, rec_d["unit"]) for pid in pids_d),
        {"unit": rec_d.get("unit") if rec_d else None,
         "pids": {str(pid): cgroup_has_unit(pid, rec_d["unit"]) for pid in pids_d}})
    # the allocation-scope record must not count as a service/lease interval
    probe_root = make_root("d_scan_probe", 60.0)
    (probe_root / "lease-records").mkdir(exist_ok=True)
    shutil.copy2(rec_path_d, probe_root / "lease-records" / rec_path_d.name)
    spec = importlib.util.spec_from_file_location("aj_scan_probe", probe_root / "a4_job.py")
    ajp = importlib.util.module_from_spec(spec); spec.loader.exec_module(ajp)
    used_p = ajp._used_pair_hours()
    chk("scope_record_not_pair_hours_start", abs(used_p) < 1e-12, {"used_pair_hours": used_p})
    # first pair through its own scope
    stub_pidf = WORK / "d_stub_worker.pid"
    stub_hb = WORK / "d_stub_worker.hb"
    env_first = base_env(4.0, {"A4_TEST_SPAWN_WORKER": "0"})
    p = run_script("d_start_first_pair", root_d, "start_first_pair.sh", ["test-job-d"],
                   env_extra=env_first, timeout=25)
    first_doc = {}
    try:
        first_doc = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        pass
    chk("d_first_pair_rc_output",
        p.returncode == 0 and first_doc.get("stub_lease_runner") is True
        and first_doc.get("cgroup_ok") is True
        and first_doc.get("scope_unit") == (scope_record_for(root_d, "start_first_pair.sh")[1] or {}).get("unit"),
        {"rc": p.returncode, "stdout_tail": p.stdout[-400:], "stderr_tail": p.stderr[-300:]})
    rec_fp_path, rec_fp = scope_record_for(root_d, "start_first_pair.sh")
    chk("d_first_pair_scope_record", rec_fp is not None and rec_fp.get("seconds", 0) > 0, rec_fp)
    if rec_fp:
        wait_for(lambda: unit_active(rec_fp["unit"]) != "active", timeout=4)
        chk("d_first_pair_scope_collected", unit_active(rec_fp["unit"]) != "active",
            {"unit": rec_fp["unit"], "state": unit_active(rec_fp["unit"])})
    # wrong A4_SCOPE_UNIT is refused before the job starts
    env_bad = base_env(4.0, {"A4_SCOPE_UNIT": "pbc-a4-wrong.scope"})
    p_bad = run_script("d_wrong_scope_refused", root_d, "start_continuation.sh", ["test-job-bad"],
                       env_extra={**env_bad}, timeout=10, expect_rc=None)
    chk("d_wrong_scope_refused",
        p_bad.returncode != 0 and "does not end in A4_SCOPE_UNIT" in p_bad.stderr,
        {"rc": p_bad.returncode, "stderr": p_bad.stderr[-300:]})
    # stop
    p_stop = run_script("d_stop_services", root_d, "stop_services.sh", env_extra=env_d, timeout=20)
    chk("d_stop_services_rc", p_stop.returncode == 0, {"rc": p_stop.returncode, "stderr": p_stop.stderr[-300:]})
    stop_files = list((root_d / "service-records").glob("service-stop-*.json"))
    stop_svcs = set()
    for sf in stop_files:
        try:
            stop_svcs.add(read_json(sf).get("service"))
        except Exception:
            pass
    chk("d_stop_records_written", {"proposer", "sidecar", "watchdog", "backstop"} <= stop_svcs,
        {"stop_services": sorted(str(x) for x in stop_svcs), "count": len(stop_files)})
    wait_for(lambda: all(not proc_alive(pid) for pid in pids_d), timeout=8)
    if rec_d:
        wait_for(lambda: unit_active(rec_d["unit"]) != "active", timeout=5)
        chk("d_services_scope_collected", unit_active(rec_d["unit"]) != "active",
            {"unit": rec_d["unit"], "state": unit_active(rec_d["unit"])})
    try:
        tok_d = (root_d / "allocation-token").read_text().strip()
        chk("d_no_process_left", not token_processes(tok_d), {"left": token_processes(tok_d)})
    except Exception as exc:
        chk("d_no_process_left", False, repr(exc))
    cleanup(root_d, pids_d)

    # ---------------------------------------------------------- (a) job-script scope, watchdog+backstop killed
    margin = 4.0
    allowed = 12.0
    env_base = {"margin": margin}
    root_a = make_root("a_job_scope", allowed, patch_fault=True, stub_lease=True)
    pidf_a = WORK / "a_worker.pid"; hb_a = WORK / "a_worker.hb"; fault_a = WORK / "a_fault.pids"
    env_a = base_env(margin, {"A4_TEST_SPAWN_WORKER": "1", "A4_TEST_WORKER_PID_FILE": str(pidf_a),
                              "A4_TEST_WORKER_HEARTBEAT": str(hb_a), "A4_TEST_FAULT_PIDS": str(fault_a)})
    p_sa = run_script("a_start_services", root_a, "start_services.sh", env_extra=base_env(margin), timeout=25)
    chk("a_start_services_rc", p_sa.returncode == 0, {"rc": p_sa.returncode, "stderr": p_sa.stderr[-300:]})
    doc_a = json.loads(p_sa.stdout)
    rec_a_svc_path, rec_a_svc = scope_record_for(root_a, "start_services.sh")
    # kill watchdog and backstop at once
    for key in ("watchdog", "backstop"):
        pid = doc_a.get(key, {}).get("pid")
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
    wait_for(lambda: not proc_alive(doc_a["watchdog"]["pid"]) and not proc_alive(doc_a["backstop"]["pid"]), timeout=3)
    chk("a_watchdog_backstop_killed",
        not proc_alive(doc_a["watchdog"]["pid"]) and not proc_alive(doc_a["backstop"]["pid"]),
        {"watchdog": doc_a["watchdog"]["pid"], "backstop": doc_a["backstop"]["pid"]})
    # start continuation job in its own scope; its lease_runner stub spawns the detached worker
    cont = subprocess.Popen(["bash", str(root_a / "scripts" / "start_continuation.sh"), "test-job-a"],
                            env=env_a, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    ok_pid = wait_for(lambda: pidf_a.is_file() and pidf_a.read_text().strip().isdigit(), timeout=6)
    try:
        worker_a = int(pidf_a.read_text().strip()) if ok_pid else 0
    except Exception:
        worker_a = 0
    chk("a_worker_started", worker_a > 0 and proc_alive(worker_a), {"pid": worker_a})
    # all metadata reads of the worker fail for our scripts
    if worker_a:
        fault_a.write_text(str(worker_a))
        os.environ["A4_TEST_FAULT_PIDS"] = str(fault_a)
        C_a = load_common(root_a)
        st_a = C_a.proc_stat(worker_a)
        ow_a = C_a.proc_owner_matches(worker_a, UID)
        ev_a = C_a.environ_has_token(worker_a, (root_a / "allocation-token").read_text().strip()
                                     if (root_a / "allocation-token").is_file() else "x")
        chk("a_metadata_reads_fail_for_scripts",
            st_a.get("status") == "unknown" and ow_a == "unknown" and ev_a == "unknown",
            {"stat": st_a, "owner": ow_a, "environ": ev_a})
        # ignores TERM, HUP, INT and keeps its heartbeat
        hb_before = read_json(hb_a)["epoch"] if hb_a.is_file() else 0
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            try:
                os.kill(worker_a, sig)
            except OSError:
                pass
        time.sleep(0.4)
        hb_after = read_json(hb_a)["epoch"] if hb_a.is_file() else 0
        chk("a_worker_ignores_signals",
            proc_alive(worker_a) and hb_after > hb_before,
            {"alive": proc_alive(worker_a), "hb_before": hb_before, "hb_after": hb_after})
        rec_a_path, rec_a = scope_record_for(root_a, "start_continuation.sh")
        chk("a_continuation_scope_record", rec_a is not None, rec_a)
        expected_scope_end = rec_a["started_epoch"] + rec_a["seconds"] if rec_a else 0
        allocation_end = float(doc_a.get("allocation_end_epoch") or 0)
        dead = wait_for(lambda: not proc_alive(worker_a), timeout=max(3.0, expected_scope_end - time.time() + 6.0))
        death_epoch = time.time()
        last_hb = read_json(hb_a)["epoch"] if hb_a.is_file() else None
        chk("a_worker_killed_by_scope", dead and death_epoch < allocation_end,
            {"dead": dead, "death_epoch": death_epoch, "expected_scope_end": expected_scope_end,
             "allocation_end": allocation_end, "last_hb": last_hb,
             "unit": rec_a.get("unit") if rec_a else None})
        chk("a_time_measured_outside_heartbeat",
            dead and last_hb is not None and last_hb < allocation_end
            and abs(death_epoch - expected_scope_end) <= 3.0,
            {"death_minus_expected": death_epoch - expected_scope_end,
             "last_hb_minus_allocation_end": (last_hb - allocation_end) if last_hb else None})
        try:
            cont.wait(timeout=5)
        except subprocess.TimeoutExpired:
            cont.kill()
        try:
            tok_a = (root_a / "allocation-token").read_text().strip()
            wait_for(lambda: not token_processes(tok_a), timeout=4)
            chk("a_no_process_left_after_cutoff", not token_processes(tok_a), token_processes(tok_a))
        except Exception as exc:
            chk("a_no_process_left_after_cutoff", False, repr(exc))
        for p_rec, rec in scope_records(root_a):
            if rec.get("unit"):
                wait_for(lambda u=rec["unit"]: unit_active(u) != "active", timeout=4)
        chk("a_scopes_collected",
            all(unit_active(rec["unit"]) != "active" for _p, rec in scope_records(root_a)),
            {rec.get("unit"): unit_active(rec["unit"]) for _p, rec in scope_records(root_a)})
    cleanup(root_a, [worker_a, doc_a["watchdog"]["pid"], doc_a["backstop"]["pid"]]
            + [x["pid"] for x in doc_a.get("services", [])])
    os.environ.pop("A4_TEST_FAULT_PIDS", None)

    # ---------------------------------------------------------- (b) services script scope, detached worker
    root_b = make_root("b_services_scope", allowed, proposer_mode="spawn",
                       proposer_pid_file=str(WORK / "b_worker.pid"),
                       proposer_hb=str(WORK / "b_worker.hb"), patch_fault=True)
    pidf_b = WORK / "b_worker.pid"; hb_b = WORK / "b_worker.hb"; fault_b = WORK / "b_fault.pids"
    env_b = base_env(margin, {"A4_TEST_FAULT_PIDS": str(fault_b)})
    p_sb = run_script("b_start_services", root_b, "start_services.sh", env_extra=env_b, timeout=25)
    chk("b_start_services_rc", p_sb.returncode == 0, {"rc": p_sb.returncode, "stderr": p_sb.stderr[-400:]})
    doc_b = json.loads(p_sb.stdout) if p_sb.returncode == 0 else {}
    rec_b_path, rec_b = scope_record_for(root_b, "start_services.sh")
    # kill watchdog and backstop at once
    for key in ("watchdog", "backstop"):
        pid = doc_b.get(key, {}).get("pid")
        if pid:
            try:
                os.kill(pid, signal.SIGKILL)
            except OSError:
                pass
    wait_for(lambda: doc_b.get("watchdog") and doc_b.get("backstop")
             and not proc_alive(doc_b["watchdog"]["pid"]) and not proc_alive(doc_b["backstop"]["pid"]), timeout=3)
    chk("b_watchdog_backstop_killed",
        bool(doc_b.get("watchdog")) and not proc_alive(doc_b["watchdog"]["pid"])
        and not proc_alive(doc_b["backstop"]["pid"]),
        {"watchdog": doc_b.get("watchdog", {}).get("pid"), "backstop": doc_b.get("backstop", {}).get("pid")})
    ok_pidb = wait_for(lambda: pidf_b.is_file() and pidf_b.read_text().strip().isdigit(), timeout=6)
    worker_b = int(pidf_b.read_text().strip()) if ok_pidb else 0
    chk("b_worker_started", worker_b > 0 and proc_alive(worker_b), {"pid": worker_b})
    if worker_b and rec_b:
        fault_b.write_text(str(worker_b))
        os.environ["A4_TEST_FAULT_PIDS"] = str(fault_b)
        C_b = load_common(root_b)
        st_b = C_b.proc_stat(worker_b)
        ow_b = C_b.proc_owner_matches(worker_b, UID)
        ev_b = C_b.environ_has_token(worker_b, (root_b / "allocation-token").read_text().strip()
                                     if (root_b / "allocation-token").is_file() else "x")
        chk("b_metadata_reads_fail_for_scripts",
            st_b.get("status") == "unknown" and ow_b == "unknown" and ev_b == "unknown",
            {"stat": st_b, "owner": ow_b, "environ": ev_b})
        chk("b_worker_in_services_scope", cgroup_has_unit(worker_b, rec_b["unit"]),
            {"unit": rec_b["unit"]})
        hb_before = read_json(hb_b)["epoch"] if hb_b.is_file() else 0
        for sig in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
            try:
                os.kill(worker_b, sig)
            except OSError:
                pass
        time.sleep(0.4)
        hb_after = read_json(hb_b)["epoch"] if hb_b.is_file() else 0
        chk("b_worker_ignores_signals",
            proc_alive(worker_b) and hb_after > hb_before,
            {"alive": proc_alive(worker_b), "hb_before": hb_before, "hb_after": hb_after})
        expected_scope_end = rec_b["started_epoch"] + rec_b["seconds"]
        allocation_end = float(doc_b.get("allocation_end_epoch") or 0)
        dead = wait_for(lambda: not proc_alive(worker_b), timeout=max(3.0, expected_scope_end - time.time() + 6.0))
        death_epoch = time.time()
        last_hb = read_json(hb_b)["epoch"] if hb_b.is_file() else None
        chk("b_worker_killed_by_scope", dead and death_epoch < allocation_end,
            {"dead": dead, "death_epoch": death_epoch, "expected_scope_end": expected_scope_end,
             "allocation_end": allocation_end, "last_hb": last_hb})
        chk("b_time_measured_outside_heartbeat",
            dead and last_hb is not None and last_hb < allocation_end
            and abs(death_epoch - expected_scope_end) <= 3.0,
            {"death_minus_expected": death_epoch - expected_scope_end,
             "last_hb_minus_allocation_end": (last_hb - allocation_end) if last_hb else None})
        svc_pids = [x["pid"] for x in doc_b.get("services", [])]
        wait_for(lambda: all(not proc_alive(p) for p in svc_pids), timeout=5)
        chk("b_services_killed_by_scope", all(not proc_alive(p) for p in svc_pids),
            {"pids": {str(p): proc_alive(p) for p in svc_pids}})
        try:
            tok_b = (root_b / "allocation-token").read_text().strip()
            wait_for(lambda: not token_processes(tok_b), timeout=4)
            chk("b_no_process_left_after_cutoff", not token_processes(tok_b), token_processes(tok_b))
        except Exception as exc:
            chk("b_no_process_left_after_cutoff", False, repr(exc))
        for p_rec, rec in scope_records(root_b):
            if rec.get("unit"):
                wait_for(lambda u=rec["unit"]: unit_active(u) != "active", timeout=4)
        chk("b_scopes_collected",
            all(unit_active(rec["unit"]) != "active" for _p, rec in scope_records(root_b)),
            {rec.get("unit"): unit_active(rec["unit"]) for _p, rec in scope_records(root_b)})
    cleanup(root_b, [worker_b] + [x["pid"] for x in doc_b.get("services", [])]
            + [doc_b.get(k, {}).get("pid") for k in ("watchdog", "backstop")])
    os.environ.pop("A4_TEST_FAULT_PIDS", None)

    result = {"task": "compute/20261217-48", "mode": "p1_plants_synthetic",
              "host": socket.gethostname(), "stage": str(STAGE), "work": str(WORK),
              "started_utc": started_utc, "finished_utc": utc(),
              "ok": not failures, "failures": failures, "checks": results}
    write_json(WORK / "result.json", result)
    print(json.dumps({"ok": result["ok"], "failures": failures, "checks": len(results)}, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(run_all())
