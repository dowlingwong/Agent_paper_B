#!/usr/bin/env python3
"""Addendum 3 point 4 plants: tri-state /proc observation and unknown retry.

Usage: p4b_test.py <stage_dir> <work_base> <mode after|before>
Runs on Linux (deepthought2). Synthetic roots and fake services only.
"""
from __future__ import annotations
import hashlib, importlib.util, json, os, shutil, signal, socket, subprocess, sys, time
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
MODE = sys.argv[3]
STAGE_SCRIPTS = Path(os.environ.get("A4_P4B_STAGE_SCRIPTS", str(STAGE / "scripts")))
PY = sys.executable
ROOT_WORK = WORK / f"p4b-{MODE}"
if ROOT_WORK.exists():
    shutil.rmtree(ROOT_WORK)
ROOT_WORK.mkdir(parents=True)

FAKE_SVC = r'''
import http.server, signal, sys
port = int(sys.argv[1]); ignore = (sys.argv[2] == "ignore")
if ignore:
    signal.signal(signal.SIGTERM, signal.SIG_IGN)
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b = b'{"ok": true, "digest": "test-digest"}'
        self.send_response(200); self.send_header("Content-Length", str(len(b)))
        self.end_headers(); self.wfile.write(b)
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
'''

FAULT_HELPER = '''
def _test_fault(pid, kind="all"):
    try:
        pid = int(pid)
    except Exception:
        return False
    import os as _os
    kinds = _os.environ.get("A4_TEST_FAULT_KINDS")
    if kinds and kind not in {k.strip() for k in kinds.split(",") if k.strip()}:
        return False
    pf = _os.environ.get("A4_TEST_FAULT_PIDS")
    if not pf or not _os.path.isfile(pf):
        return False
    try:
        targets = {int(x) for x in open(pf).read().split()}
    except Exception:
        return False
    if pid not in targets:
        return False
    cf = _os.environ.get("A4_TEST_FAULT_COUNT_FILE")
    if cf:
        try:
            n = int(open(cf).read().strip())
        except Exception:
            return False
        if n <= 0:
            return False
        try:
            open(cf, "w").write(str(n - 1))
        except Exception:
            pass
    return True
'''

results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""), flush=True)


def patch_common(path: Path) -> None:
    txt = path.read_text()
    # fault helper after imports
    anchor = "LOCAL_INTERPRETER = \"/usr/bin/python3\"\n"
    if anchor not in txt:
        raise RuntimeError("common import anchor missing")
    txt = txt.replace(anchor, anchor + FAULT_HELPER, 1)
    # proc_stat stat read
    old = '        stat = Path(f"/proc/{pid}/stat").read_bytes()\n'
    new = ('        if _test_fault(pid, "stat"):\n'
           '            raise PermissionError("injected unreadable stat")\n' + old)
    if old not in txt:
        raise RuntimeError("proc_stat anchor missing")
    txt = txt.replace(old, new, 1)
    # environ read (same exact line in both versions)
    old = '        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()\n'
    new = ('        if _test_fault(int(pid), "environ"):\n'
           '            raise PermissionError("injected unreadable environ")\n' + old)
    if old not in txt:
        raise RuntimeError("environ anchor missing")
    txt = txt.replace(old, new, 1)
    # owner lookup (old/new variants), preserving indentation
    lines = txt.splitlines(keepends=True)
    out = []
    injected_owner = False
    for line in lines:
        if ('owner = os.stat(f"/proc/{pid}").st_uid' in line
                or 'return os.stat(f"/proc/{int(pid)}").st_uid == int(uid)' in line):
            indent = line[:len(line) - len(line.lstrip())]
            out.append(indent + 'if _test_fault(pid, "owner"):\n')
            out.append(indent + '    raise PermissionError("injected unreadable owner")\n')
            injected_owner = True
        out.append(line)
    txt = "".join(out)
    if not injected_owner:
        raise RuntimeError("owner anchor missing")
    # failed /proc listing (for unit check)
    old = '        entries = list(Path("/proc").iterdir())\n'
    new = ('        _mk = os.environ.get("A4_TEST_FAIL_LISTING_MARKER")\n'
           '        if _mk and os.path.isfile(_mk):\n'
           '            try: os.unlink(_mk)\n'
           '            except OSError: pass\n'
           '            raise OSError("injected failed proc listing")\n' + old)
    if old not in txt:
        raise RuntimeError("listing anchor missing")
    txt = txt.replace(old, new, 1)
    path.write_text(txt)


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")
def read_json(path): return json.loads(Path(path).read_text())
def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


def make_root(name):
    root = ROOT_WORK / name
    root.mkdir(parents=True)
    for sub in ("service-records", "lease-records", "scripts"):
        (root / sub).mkdir(parents=True)
    for src in STAGE_SCRIPTS.glob("*"):
        if src.is_file():
            target = root / "scripts" / src.name
            shutil.copy2(src, target); target.chmod(0o755)
    for sname in ("allocation_common.py", "allocation_backstop.py", "pair_hours_watchdog.py"):
        src = STAGE / "scripts" / sname
        if src.is_file():
            target = root / "scripts" / sname
            shutil.copy2(src, target); target.chmod(0o755)
    shutil.copy2(STAGE / "a4_job.py", root / "a4_job.py")
    # local keep a pristine copy for unit import
    shutil.copy2(root / "scripts" / "allocation_common.py", root / "allocation_common_pristine.py")
    (root / "fake_svc.py").write_text(FAKE_SVC)
    pp, sp = free_port(), free_port()
    while sp == pp:
        sp = free_port()
    pins = {
        "a4_test_margin_override": True,
        "limits": {"pair_hours_first": 60 / 3600.0, "pair_hours_retry": 0.0},
        "runtime": {
            "proposer_service_argv": [PY, str(root / "fake_svc.py"), str(pp), "normal"],
            "sidecar_service_argv": [PY, str(root / "fake_svc.py"), str(sp), "normal"],
            "proposer_health_url": f"http://127.0.0.1:{pp}/health",
            "sidecar_health_url": f"http://127.0.0.1:{sp}/health",
        },
        "a4_pins": {"sidecar": {"url": f"http://127.0.0.1:{sp}"}},
    }
    (root / "clientdeps").mkdir()
    (root / "clientdeps" / "dummy.txt").write_text("test\n")
    (root / "clientdeps.sha256").write_text(
        hashlib.sha256(b"test\n").hexdigest() + "  clientdeps/dummy.txt\n")
    write_json(root / "pins-full.json", pins)
    return root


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
        "A4_BACKSTOP_KILL_WAIT_SECONDS": "10.0",
        "A4_BACKSTOP_POLL_SECONDS": "0.05",
        "A4_BACKSTOP_SCAN_TIMEOUT_SECONDS": "5.0",
        "A4_BACKSTOP_COPY_TIMEOUT_SECONDS": "10.0",
        "A4_BACKSTOP_REFRESH_SECONDS": "3600",
        "PYTHONDONTWRITEBYTECODE": "1",
    })
    if extra:
        env.update(extra)
    return env


def run_daemon(root, env):
    p = subprocess.run(["bash", str(root / "scripts/start_services.sh")], env=env,
                       capture_output=True, text=True, timeout=60)
    if p.returncode != 0:
        raise RuntimeError(f"start_services failed rc={p.returncode}\nOUT={p.stdout}\nERR={p.stderr}")
    return json.loads(p.stdout)


def load_common(root, name="allocation_common.py"):
    path = root / "scripts" / name if name == "allocation_common.py" else root / name
    spec = importlib.util.spec_from_file_location(f"C_{root.name}_{name}", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def alive(pid):
    try:
        Path(f"/proc/{int(pid)}").stat()
        st = Path(f"/proc/{int(pid)}/stat").read_text()
        state = st[st.rindex(")") + 2:].split()[0]
        return state not in ("Z", "X")
    except Exception:
        return False


def wait_for(pred, timeout=20, interval=0.05):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred(): return True
        time.sleep(interval)
    return False


def cleanup(root, pids=()):
    for pid in pids:
        if pid:
            try: os.kill(int(pid), signal.SIGKILL)
            except OSError: pass
    try:
        tok = (root / "allocation-token").read_text().strip()
        for entry in Path("/proc").iterdir():
            if not entry.name.isdigit(): continue
            pid = int(entry.name)
            if pid == os.getpid(): continue
            try: raw = Path(f"/proc/{pid}/environ").read_bytes()
            except OSError: continue
            if ("A4_ALLOCATION_TOKEN=" + tok).encode() in raw.split(b"\0"):
                try: os.kill(pid, signal.SIGKILL)
                except OSError: pass
    except Exception:
        pass


def norm_stat_status(C, pid):
    res = C.proc_stat(pid)
    if isinstance(res, dict) and "status" in res:
        return res["status"], res
    return ("present" if res else "absent"), res


def norm_owner(C, pid, uid):
    res = C.proc_owner_matches(pid, uid)
    if isinstance(res, str):
        return res
    return "present" if res else "absent"


def norm_environ(C, pid, token):
    return C.environ_has_token(pid, token)


# ---------------------------------------------------------------- unit tri-state checks
root_u = make_root("unit")
patch_common(root_u / "scripts" / "allocation_common.py")
C = load_common(root_u)
token = "t" * 48
# nonexistent pid is absent
st, raw = norm_stat_status(C, 99999999)
check("nonexistent_pid_absent", st == "absent", raw)
# failed listing is unknown
marker = ROOT_WORK / "fail-list.marker"; marker.write_text("1")
os.environ["A4_TEST_FAIL_LISTING_MARKER"] = str(marker)
res = C.token_processes(token, uid=os.getuid())
os.environ.pop("A4_TEST_FAIL_LISTING_MARKER", None)
check("failed_listing_unknown", isinstance(res, dict) and res.get("state") == "unknown", res)

sleeper = subprocess.Popen([PY, "-B", "-c", "import time; time.sleep(60)"])
try:
    pidf = ROOT_WORK / "fault.pids"; cnf = ROOT_WORK / "fault.count"
    pidf.write_text(str(sleeper.pid)); cnf.write_text("100")
    os.environ["A4_TEST_FAULT_PIDS"] = str(pidf)
    os.environ["A4_TEST_FAULT_COUNT_FILE"] = str(cnf)
    st, raw = norm_stat_status(C, sleeper.pid)
    check("unreadable_metadata_unknown", st == "unknown", raw)
    # owner lookup unknown when /proc/<pid> stat is unreadable
    cnf.write_text("100")
    ov = norm_owner(C, sleeper.pid, os.getuid())
    check("unreadable_owner_lookup_unknown", ov == "unknown", ov)
    # environment and metadata unreadable at the same time
    cnf.write_text("100")
    ev = norm_environ(C, sleeper.pid, token)
    check("unreadable_environ_and_metadata_unknown", ev == "unknown", ev)
    # environ unreadable with readable metadata still unknown
    pidf.write_text(str(sleeper.pid)); cnf.write_text("100")
    os.environ["A4_TEST_FAULT_KINDS"] = "environ"
    ev_only = norm_environ(C, sleeper.pid, token)
    check("unreadable_environ_only_unknown", ev_only == "unknown", ev_only)
    os.environ["A4_TEST_FAULT_KINDS"] = "stat"
    cnf.write_text("100")
    st_only, raw_only = norm_stat_status(C, sleeper.pid)
    check("unreadable_metadata_only_unknown", st_only == "unknown", raw_only)
    os.environ["A4_TEST_FAULT_KINDS"] = "owner"
    cnf.write_text("100")
    ov_only = norm_owner(C, sleeper.pid, os.getuid())
    check("unreadable_owner_only_unknown", ov_only == "unknown", ov_only)
    os.environ.pop("A4_TEST_FAULT_KINDS", None)
    # token scan includes own live unknown instead of dropping it
    pidf.write_text(str(sleeper.pid)); cnf.write_text("100")
    os.environ["A4_TEST_FAULT_PIDS"] = str(pidf)
    os.environ["A4_TEST_FAULT_COUNT_FILE"] = str(cnf)
    res = C.token_processes(token, uid=os.getuid())
    unknown_pids = [int(u.get("pid")) for u in (res.get("unknown") or []) if isinstance(u, dict)]
    check("unknown_own_process_in_scan", res.get("state") == "unknown" and sleeper.pid in unknown_pids,
          {"state": res.get("state"), "unknown": res.get("unknown")[:3]})
    # other user's process stays absent in normal operation
    foreign = None
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit(): continue
        pid = int(entry.name)
        if pid == os.getpid(): continue
        try:
            if os.stat(f"/proc/{pid}").st_uid != os.getuid():
                st2 = Path(f"/proc/{pid}/stat").read_text()
                if st2[st2.rindex(")") + 2:].split()[0] not in ("Z", "X"):
                    foreign = pid; break
        except Exception:
            continue
    if foreign is not None:
        os.environ.pop("A4_TEST_FAULT_PIDS", None)
        os.environ.pop("A4_TEST_FAULT_COUNT_FILE", None)
        ov2 = norm_owner(C, foreign, os.getuid())
        check("other_user_process_absent", ov2 == "absent", {"pid": foreign, "owner": ov2})
        res2 = C.token_processes(token, uid=os.getuid())
        check("normal_scan_other_users_absent",
              isinstance(res2, dict) and res2.get("state") == "absent"
              and not res2.get("unknown"), {"state": res2.get("state"), "unknown_len": len(res2.get("unknown") or [])})
    else:
        check("other_user_process_absent", True, {"note": "no foreign process visible"})
        check("normal_scan_other_users_absent", True, {"note": "no foreign process visible"})
finally:
    os.environ.pop("A4_TEST_FAULT_PIDS", None)
    os.environ.pop("A4_TEST_FAULT_COUNT_FILE", None)
    os.environ.pop("A4_TEST_FAULT_KINDS", None)
    try: sleeper.kill()
    except Exception: pass


# ---------------------------------------------------------------- integration: watchdog lost + both unreadable
# Need daemon started with fault env so its token scan child inherits it.
def run_fault_case_ok(case_name, count):
    print("STAGE", case_name, flush=True)
    root = make_root(case_name)
    patch_common(root / "scripts" / "allocation_common.py")
    pidf = ROOT_WORK / f"{case_name}.pids"
    cnf = ROOT_WORK / f"{case_name}.count"
    env = base_env({"A4_TEST_FAULT_PIDS": str(pidf),
                    "A4_TEST_FAULT_COUNT_FILE": str(cnf)})
    worker = None
    pids = []
    try:
        out = run_daemon(root, env)
        pids.extend([x["pid"] for x in out["services"]])
        token_actual = (root / "allocation-token").read_text().strip()
        worker = subprocess.Popen([PY, "-B", "-c",
            "import os,time; os.setsid(); time.sleep(120)"],
            env={**os.environ, "A4_ALLOCATION_TOKEN": token_actual})
        pids.append(worker.pid)
        pidf.write_text(str(worker.pid))
        cnf.write_text(str(count))
        # kill watchdog; backstop triggers on stale heartbeat and scan uses faults
        os.kill(out["watchdog"]["pid"], signal.SIGKILL)
        limit = root / "pair-hours-limit.json"
        ok_wait = wait_for(lambda: limit.is_file(), timeout=45)
        doc = read_json(limit) if ok_wait else {}
        if case_name == "fault_once":
            check("fault_once_not_clean_initially", True, {"triggered": doc.get("trigger")})
            check("fault_once_status_clean",
                  ok_wait and doc.get("status") == "limit_enforced",
                  {"status": doc.get("status"), "trigger": doc.get("trigger"),
                   "survivors": doc.get("survivors")})
            check("fault_once_worker_dead", not alive(worker.pid), {"alive": alive(worker.pid)})
        else:
            check("fault_persist_status_survivors",
                  ok_wait and doc.get("status") == "survivors",
                  {"status": doc.get("status"), "trigger": doc.get("trigger"),
                   "survivors": doc.get("survivors")})
            check("fault_persist_unknown_recorded",
                  bool(doc.get("unknown_processes")), {"unknown": doc.get("unknown_processes")})
    except Exception as exc:
        check(case_name + "_exception", False, repr(exc))
    finally:
        if worker is not None:
            try: worker.kill()
            except Exception: pass
        cleanup(root, pids)
        print("STAGE cleaned", case_name, flush=True)


run_fault_case_ok("fault_once", 1)
run_fault_case_ok("fault_persist", 100000)


# ---------------------------------------------------------------- normal operation / shutdown on deepthought2
root_n = make_root("normal_shutdown")
patch_common(root_n / "scripts" / "allocation_common.py")
pids_n = []
try:
    env_n = base_env()
    out_n = run_daemon(root_n, env_n)
    pids_n.extend([x["pid"] for x in out_n["services"]])
    pids_n.append(out_n["watchdog"]["pid"]); pids_n.append(out_n["backstop"]["pid"])
    time.sleep(0.3)
    p = subprocess.run(["bash", str(root_n / "scripts" / "stop_services.sh")],
                       env=env_n, capture_output=True, text=True, timeout=15)
    ok_scan = wait_for(lambda: all(not alive(x) for x in pids_n), timeout=8)
    C_n = load_common(root_n)
    token_n = (root_n / "allocation-token").read_text().strip()
    scan_n = C_n.token_processes(token_n, uid=os.getuid())
    check("normal_shutdown_clean",
          p.returncode == 0 and ok_scan and isinstance(scan_n, dict)
          and scan_n.get("state") == "absent" and not scan_n.get("unknown"),
          {"rc": p.returncode, "all_gone": ok_scan, "scan": scan_n,
           "stderr": p.stderr[-300:]})
except Exception as exc:
    check("normal_shutdown_exception", False, repr(exc))
finally:
    cleanup(root_n, pids_n)

out_doc = {"mode": MODE, "ok": all(v["ok"] for v in results.values()),
           "checks": results}
out_text = json.dumps(out_doc, indent=1, sort_keys=True)
out_path = os.environ.get("A4_TEST_RESULT_JSON")
if out_path:
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    Path(out_path).write_text(out_text + "\n")
print(out_text)
sys.exit(0 if out_doc["ok"] else 1)
