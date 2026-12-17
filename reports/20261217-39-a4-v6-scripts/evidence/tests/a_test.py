#!/usr/bin/env python3
import json, os, shutil, signal, socket, subprocess, sys, time
from pathlib import Path

BASE = Path(sys.argv[1]).resolve()
STAGE = BASE / "stage"
PY = "/home/dwong/anaconda3/bin/python3"
sys.path.insert(0, str(STAGE / "scripts"))
import allocation_common as C

APY = "/home/dwong/anaconda3/bin/python3"
WORK = BASE / "a-work"
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir()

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

def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p

def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")

def read_json(path):
    return json.loads(Path(path).read_text())

def sha_file(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def make_root(name, *, ignore_sidecar=False, ignore_proposer=False, margin=3.0, extra=2.0):
    root = WORK / name
    (root / "service-records").mkdir(parents=True)
    (root / "lease-records").mkdir(parents=True)
    (root / "scripts").mkdir(parents=True)
    for src in list((STAGE / "scripts").glob("*")):
        if src.is_file():
            shutil.copy2(src, root / "scripts" / src.name)
            (root / "scripts" / src.name).chmod(0o755)
    shutil.copy2(STAGE / "a4_job.py", root / "a4_job.py")
    (root / "fake_svc.py").write_text(FAKE_SVC)
    pp, sp = free_port(), free_port()
    while sp == pp:
        sp = free_port()
    pins = {
        "limits": {"pair_hours_first": (margin + extra) / 3600.0, "pair_hours_retry": 0.0},
        "runtime": {
            "proposer_service_argv": [PY, str(root / "fake_svc.py"), str(pp), "ignore" if ignore_proposer else "normal"],
            "sidecar_service_argv": [PY, str(root / "fake_svc.py"), str(sp), "ignore" if ignore_sidecar else "normal"],
            "proposer_health_url": f"http://127.0.0.1:{pp}/health",
            "sidecar_health_url": f"http://127.0.0.1:{sp}/health",
        },
        "a4_pins": {"sidecar": {"url": f"http://127.0.0.1:{sp}"}},
    }
    write_json(root / "pins-full.json", pins)
    return root, margin, extra

def base_env(extra=None):
    env = os.environ.copy()
    env.update({"A4_WATCHDOG_MARGIN_SECONDS": "3.0",
                "A4_WATCHDOG_GRACE_SECONDS": "0.9",
                "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.9",
                "A4_WATCHDOG_JOB_KILL_WAIT_SECONDS": "0.3",
                "A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS": "0.3",
                "A4_WATCHDOG_COPY_TIMEOUT_SECONDS": "0.6",
                "A4_BACKSTOP_STALE_SECONDS": "2",
                "A4_BACKSTOP_KILL_WAIT_SECONDS": "2",
                "PYTHONDONTWRITEBYTECODE": "1"})
    if extra: env.update(extra)
    return env

def run(cmd, env, timeout=45):
    p = subprocess.run(cmd, env=env, text=True, capture_output=True, timeout=timeout)
    return p

def token_of(root):
    return (root / "allocation-token").read_text().strip()

def token_scan(root):
    tok = token_of(root)
    return C.token_processes(tok, uid=os.getuid())

def token_procs(root):
    res = token_scan(root)
    if isinstance(res, dict) and "procs" in res:
        return res["procs"]
    return res

def alive(pid):
    return C.proc_alive(pid)

def start(root, env):
    p = run(["bash", str(root / "scripts/start_services.sh")], env)
    if p.returncode != 0:
        raise RuntimeError(f"start_services failed rc={p.returncode}\nOUT={p.stdout}\nERR={p.stderr}")
    return json.loads(p.stdout)

def wait_for(pred, timeout=20, interval=0.1):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        if pred(): return True
        time.sleep(interval)
    return False

def cleanup(root, extra_pids=()):
    for pid in extra_pids:
        try: os.kill(int(pid), signal.SIGKILL)
        except OSError: pass
    if (root / "scripts" / "stop_services.sh").is_file():
        try:
            subprocess.run(["bash", str(root / "scripts" / "stop_services.sh")],
                           env=base_env(), capture_output=True, text=True, timeout=15)
        except Exception: pass
    try:
        for p in list(token_procs(root).keys() if isinstance(token_procs(root), dict) else token_procs(root)):
            try: os.kill(int(p), signal.SIGKILL)
            except OSError: pass
    except Exception: pass

results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + (f" {detail}" if not cond else ""))

# 1 normal start/stop, records, token env, local dir
root, margin, extra = make_root("01-normal")
env = base_env()
try:
    out = start(root, env)
    check("normal_started", out.get("status") == "started" and "backstop" in out and "watchdog" in out)
    token = token_of(root)
    local_dir = Path(out["local_dir"])
    st = os.stat(local_dir)
    check("local_dir_private", (st.st_mode & 0o777) == 0o700,
          oct(st.st_mode & 0o777))
    check("local_copies_present",
          all((local_dir / n).is_file() for n in ("pair_hours_watchdog.py", "allocation_backstop.py",
                                                  "allocation_common.py", "a4_job.py", "allocation.json")))
    check("local_dir_on_local_disk", str(local_dir).startswith(("/dev/shm/", "/tmp/")))
    check("token_file_private", (os.stat(root / "allocation-token").st_mode & 0o777) == 0o600)
    svc = {x["service"]: x for x in out["services"]}
    check("service_env_has_token",
          all(token_of(root) in Path(f"/proc/{svc[s]['pid']}/environ").read_bytes().decode("latin1")
              for s in ("proposer", "sidecar")))
    starts = {}
    for path in (root / "service-records").glob("service-start-*.json"):
        d = read_json(path); starts[d["service"]] = d
    check("start_records_four", set(starts) == {"proposer", "sidecar", "watchdog", "backstop"},
          sorted(starts))
    state_doc = read_json(local_dir / "allocation.json")
    li = state_doc.get("local_interpreter") or {}
    real_local = os.path.realpath("/usr/bin/python3")
    wd_pid = out["watchdog"]["pid"]; bp_pid = out["backstop"]["pid"]
    exe_ok = (os.path.realpath(f"/proc/{wd_pid}/exe") == real_local
              and os.path.realpath(f"/proc/{bp_pid}/exe") == real_local)
    check("local_interpreter_recorded_and_used",
          li.get("path") == "/usr/bin/python3" and li.get("real_path") == real_local
          and li.get("sha256") == sha_file("/usr/bin/python3") and exe_ok,
          {"li": li, "exe_ok": exe_ok,
           "wd_exe": os.path.realpath(f"/proc/{wd_pid}/exe"),
           "bp_exe": os.path.realpath(f"/proc/{bp_pid}/exe")})
    check("backstop_start_record_token_digest",
          (starts["backstop"].get("allocation_token_sha256")
           == __import__("hashlib").sha256(token.encode()).hexdigest()
           and starts["backstop"].get("local_interpreter", {}).get("path") == "/usr/bin/python3"),
          starts["backstop"].get("allocation_token_sha256"))
    p = run(["bash", str(root / "scripts/stop_services.sh")], env)
    check("normal_stop_rc", p.returncode == 0, {"rc": p.returncode, "err": p.stderr[-300:]})
    stops = {}
    for path in (root / "service-records").glob("service-stop-*.json"):
        d = read_json(path); stops.setdefault(d["service"], []).append(d)
    check("normal_stop_records_four", set(stops) >= {"proposer", "sidecar", "watchdog", "backstop"},
          {k: len(v) for k, v in stops.items()})
    check("normal_no_limit_file", not (root / "pair-hours-limit.json").exists())
    check("normal_all_procs_gone",
          all(not alive(x["pid"]) for x in list(starts.values())))
except Exception as exc:
    check("case_normal_exception", False, repr(exc))
finally:
    cleanup(root)

# helper: wait deadline limit and all token procs gone
def deadline_case(name, *, ignore_sidecar=False, extra_setup=None, timeout=20):
    root, margin, extra = make_root(name, ignore_sidecar=ignore_sidecar)
    env = base_env()
    started = None; extra_pids = []
    try:
        started = start(root, env)
        token = token_of(root)
        before = token_procs(root)
        if extra_setup:
            extra_pids = list(extra_setup(root, started, token, env) or [])
        t0 = time.monotonic()
        limit = root / "pair-hours-limit.json"
        ok_wait = wait_for(lambda: limit.is_file(), timeout=timeout)
        if not ok_wait:
            check(name + "_limit_written", False, {"files": sorted(p.name for p in root.iterdir())})
            return
        doc = read_json(limit)
        all_gone = wait_for(lambda: not token_procs(root), timeout=5)
        # also wait for backstop process to exit and its record to copy
        time.sleep(0.7)
        starts = {}
        for path in (root / "service-records").glob("service-start-*.json"):
            d = read_json(path); starts[d["service"]] = d
        all_procs_gone = all(not alive(d["pid"]) for d in starts.values())
        check(name + "_status", doc.get("status") == "limit_enforced", doc.get("status"))
        check(name + "_token_procs_gone", all_gone and not token_procs(root), sorted(token_procs(root)))
        check(name + "_all_study_procs_gone", all_procs_gone,
              {k: d["pid"] for k, d in starts.items() if alive(d["pid"])})
        secs = doc.get("seconds_from_deadline_to_stop")
        check(name + "_within_reserve",
              isinstance(secs, (int, float)) and -1 <= secs <= doc.get("margin_seconds", 0) + 0.5,
              {"secs": secs, "margin": doc.get("margin_seconds")})
        stop_services_present = set()
        for path in (root / "service-records").glob("service-stop-*.json"):
            stop_services_present.add(read_json(path).get("service"))
        check(name + "_stop_records", {"proposer", "sidecar", "watchdog", "backstop"} <= stop_services_present,
              sorted(stop_services_present))
        try:
            local_doc = read_json(Path(started["local_dir"]) / "pair-hours-limit.json")
        except Exception:
            local_doc = {}
        rc = local_doc.get("root_copy") or {}
        check(name + "_copy_child_local_interpreter",
              rc.get("python") == "/usr/bin/python3"
              and rc.get("python_real") == os.path.realpath("/usr/bin/python3"),
              rc)
        results[name + "_doc"] = {"ok": True, "detail": {k: doc.get(k) for k in ("status", "trigger", "triggered_by",
                                                          "seconds_from_deadline_to_stop",
                                                          "services_remaining", "job_descendants_remaining")}}
    except Exception as exc:
        check(name + "_exception", False, repr(exc))
    finally:
        cleanup(root, extra_pids)

# 2 service ignores TERM
deadline_case("02_ignore_term", ignore_sidecar=True)

# 3 stop script hangs
def setup_hang_stop(root, started, token, env):
    (root / "scripts" / "stop_services.sh").write_text("#!/bin/bash\nsleep 999\n")
    return []
deadline_case("03_stop_script_hangs", extra_setup=setup_hang_stop)

# 4 durable root becomes unavailable (root replaced by FIFO/file)
root4, _, _ = make_root("04_root_unavailable")
env4 = base_env()
try:
    out4 = start(root4, env4)
    local_dir4 = Path(out4["local_dir"])
    saved = root4.with_name("04_root_unavailable_saved")
    os.rename(root4, saved)
    root4.write_text("not a directory\n")
    ok_wait = wait_for(lambda: (local_dir4 / "pair-hours-limit.json").is_file(), timeout=15)
    wait_for(lambda: isinstance(read_json(local_dir4 / "pair-hours-limit.json").get("root_copy"), dict)
             if (local_dir4 / "pair-hours-limit.json").is_file() else False, timeout=5)
    doc_local = read_json(local_dir4 / "pair-hours-limit.json") if ok_wait else {}
    ok_gone = wait_for(lambda: C.scan_is_clean(C.token_processes(token=read_json(local_dir4 / "allocation.json")["token"], uid=os.getuid())), timeout=5)
    starts4 = {}
    for path in (saved / "service-records").glob("service-start-*.json"):
        d = read_json(path); starts4[d["service"]] = d
    time.sleep(0.5)
    check("04_root_unavailable_local_limit", ok_wait and doc_local.get("status") == "limit_enforced",
          {"ok_wait": ok_wait, "status": doc_local.get("status")})
    check("04_root_unavailable_processes_gone",
          ok_gone and all(not alive(d["pid"]) for d in starts4.values()),
          {k: d["pid"] for k, d in starts4.items() if alive(d["pid"])})
    check("04_root_unavailable_copy_failed_recorded",
          isinstance(doc_local.get("root_copy"), dict),
          doc_local.get("root_copy"))
    # restore root path for cleanup
    root4.unlink(); os.rename(saved, root4)
except Exception as exc:
    check("04_exception", False, repr(exc))
finally:
    if root4.with_name("04_root_unavailable_saved").exists():
        try:
            if root4.is_file(): root4.unlink()
            root4.with_name("04_root_unavailable_saved").rename(root4)
        except Exception: pass
    if root4.is_dir():
        cleanup(root4)

# 5 watchdog killed during hung job
def spawn_fake_job(token):
    p = subprocess.Popen([APY, "-B", "-c",
        "import os,signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(120)"],
        env={**os.environ, "A4_ALLOCATION_TOKEN": token, "PAPERB_A4_LEASE_JOB_ID": "fake-job",
             "PAPERB_A4_LEASE_RUNNING_RECORD": "fake-record"})
    return p
for case_name, kill_mode in (("05_watchdog_killed", "kill"), ("06_watchdog_frozen", "stop")):
    root, margin, extra = make_root(case_name)
    env = base_env({"A4_WATCHDOG_MARGIN_SECONDS": "10",
                    "A4_WATCHDOG_GRACE_SECONDS": "3",
                    "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "3",
                    "A4_BACKSTOP_STALE_SECONDS": "2",
                    "A4_BACKSTOP_POLL_SECONDS": "0.2"})
    # make allocation long enough not to hit deadline: override pins
    pins = read_json(root / "pins-full.json")
    pins["limits"]["pair_hours_first"] = (10 + 30) / 3600.0
    write_json(root / "pins-full.json", pins)
    fake_job = None
    try:
        out = start(root, env)
        token = token_of(root)
        fake_job = spawn_fake_job(token)
        time.sleep(0.5)
        wd = out["watchdog"]["pid"]
        if kill_mode == "kill":
            os.kill(wd, signal.SIGKILL)
        else:
            os.kill(wd, signal.SIGSTOP)
        limit = root / "pair-hours-limit.json"
        ok_wait = wait_for(lambda: limit.is_file(), timeout=12)
        doc = read_json(limit) if ok_wait else {}
        ok_gone = wait_for(lambda: not token_procs(root), timeout=4)
        time.sleep(0.5)
        services_gone = all(not alive(x["pid"]) for x in out["services"])
        wd_gone = not alive(wd)
        backstop_gone = not alive(out["backstop"]["pid"])
        check(case_name + "_limit", ok_wait and doc.get("status") == "limit_enforced"
              and doc.get("triggered_by") == "backstop"
              and doc.get("trigger") in ("watchdog_lost", "watchdog_heartbeat_stale"),
              {"status": doc.get("status"), "trigger": doc.get("trigger"),
               "triggered_by": doc.get("triggered_by")})
        check(case_name + "_all_gone",
              ok_gone and services_gone and wd_gone and backstop_gone,
              {"token": token_procs(root), "services_gone": services_gone,
               "wd_gone": wd_gone, "backstop_gone": backstop_gone})
    except Exception as exc:
        check(case_name + "_exception", False, repr(exc))
    finally:
        if fake_job is not None:
            try: fake_job.kill()
            except Exception: pass
        cleanup(root)

# 7 descendant in own session ignores TERM
def spawn_descendant(token):
    code = ("import os,signal,time\n"
            "signal.signal(signal.SIGTERM, signal.SIG_IGN)\n"
            "os.setsid()\n"
            "time.sleep(120)\n")
    p = subprocess.Popen([APY, "-B", "-c", code],
        env={**os.environ, "A4_ALLOCATION_TOKEN": token})
    return p
root7, _, _ = make_root("07_descendant")
env7 = base_env()
desc7 = None
try:
    out7 = start(root7, env7)
    token7 = token_of(root7)
    desc7 = spawn_descendant(token7)
    time.sleep(0.3)
    limit7 = root7 / "pair-hours-limit.json"
    ok_wait = wait_for(lambda: limit7.is_file(), timeout=15)
    doc7 = read_json(limit7) if ok_wait else {}
    ok_gone = wait_for(lambda: not token_procs(root7), timeout=5)
    actions = [a for job in doc7.get("running_jobs", []) for a in job.get("actions", [])]
    check("07_descendant_limit",
          ok_wait and doc7.get("status") == "limit_enforced" and ok_gone
          and any(a.startswith("KILL_descendant") or a.startswith("KILL_wrapper") for a in actions),
          {"status": doc7.get("status"), "actions": actions, "desc_alive": desc7.poll() is None})
    check("07_descendant_dead", desc7 is None or desc7.poll() is not None)
except Exception as exc:
    check("07_exception", False, repr(exc))
finally:
    if desc7 is not None:
        try: desc7.kill()
        except Exception: pass
    cleanup(root7)

# 8 backstop killed -> no new start
root8, _, _ = make_root("08_backstop_killed")
env8 = base_env()
try:
    out8 = start(root8, env8)
    bp = out8["backstop"]["pid"]
    os.kill(bp, signal.SIGKILL)
    wait_for(lambda: not alive(bp), timeout=3)
    p8 = subprocess.run([APY, "-B", "-c",
        "import sys; sys.path.insert(0, r'%s'); import a4_job; a4_job._require_running_services()" % root8],
        env={**env8, "PYTHONPATH": str(root8)}, capture_output=True, text=True, timeout=15)
    comb = p8.stdout + p8.stderr
    check("08_backstop_killed_refuses_start",
          p8.returncode != 0 and "backstop" in comb and "not alive" in comb,
          {"rc": p8.returncode, "out": comb[-400:]})
except Exception as exc:
    check("08_exception", False, repr(exc))
finally:
    cleanup(root8)

# 9 foreign process without token survives
root9, _, _ = make_root("09_foreign")
env9 = base_env()
foreign = None
try:
    out9 = start(root9, env9)
    foreign = subprocess.Popen([APY, "-B", "-c", "import time; time.sleep(120)"])
    limit9 = root9 / "pair-hours-limit.json"
    ok_wait = wait_for(lambda: limit9.is_file(), timeout=15)
    doc9 = read_json(limit9) if ok_wait else {}
    ok_gone = wait_for(lambda: not token_procs(root9), timeout=5)
    check("09_foreign_survives",
          ok_wait and doc9.get("status") == "limit_enforced" and ok_gone and foreign.poll() is None,
          {"status": doc9.get("status"), "token_gone": ok_gone,
           "foreign_alive": foreign.poll() is None})
except Exception as exc:
    check("09_exception", False, repr(exc))
finally:
    if foreign is not None:
        try: foreign.kill()
        except Exception: pass
    cleanup(root9)

# 10 stale allocation-token removed and old/missing token refused
root10, _, _ = make_root("10_old_token")
env10 = base_env()
try:
    (root10 / "allocation-token").write_text("stale-token-" + "0" * 40 + "\n")
    out10 = start(root10, env10)
    token10 = token_of(root10)
    check("10_stale_token_removed_and_replaced",
          token10 and token10 != "stale-token-" + "0" * 40
          and (root10 / "allocation-token").stat().st_mode & 0o777 == 0o600,
          {"token_len": len(token10)})
    _old_pp = env10.get("PYTHONPATH", "")
    _pp10 = str(root10) + (os.pathsep + _old_pp if _old_pp else "")
    base_env_a4 = {**env10, "PYTHONPATH": _pp10}
    env_missing = dict(base_env_a4); env_missing.pop("A4_ALLOCATION_TOKEN", None)
    token_probe = ("import sys; sys.path.insert(0, r'%s'); import a4_job; "
                   "a4_job._require_allocation_token()" % root10)
    p_missing = subprocess.run([APY, "-B", "-c", token_probe],
                               env=env_missing, capture_output=True, text=True, timeout=20)
    p_wrong = subprocess.run([APY, "-B", "-c", token_probe],
                             env={**base_env_a4, "A4_ALLOCATION_TOKEN": "stale-token-" + "0" * 40},
                             capture_output=True, text=True, timeout=20)
    check("10_missing_token_refused",
          p_missing.returncode != 0 and "A4_ALLOCATION_TOKEN is missing" in (p_missing.stdout + p_missing.stderr),
          {"rc": p_missing.returncode, "out": (p_missing.stdout + p_missing.stderr)[-300:]})
    check("10_old_token_refused",
          p_wrong.returncode != 0 and "differs from the running allocation" in (p_wrong.stdout + p_wrong.stderr),
          {"rc": p_wrong.returncode, "out": (p_wrong.stdout + p_wrong.stderr)[-300:]})
except Exception as exc:
    check("10_exception", False, repr(exc))
finally:
    cleanup(root10)

# 11 scan hangs on one pid: known processes killed first, scan timeout -> survivors
root11, _, _ = make_root("11_scan_hangs")
helper = None
try:
    # patch the throwaway copy only: environ reader blocks on one foreign pid
    cp = root11 / "scripts" / "allocation_common.py"
    txt = cp.read_text()
    old_line = '        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()\n'
    new_line = ("        _hp = os.environ.get('A4_TEST_HANG_ENVIRON_PID')\n"
                "        if _hp and str(pid) == str(_hp):\n"
                "            import time as _time\n"
                "            _time.sleep(3600)\n"
                + old_line)
    if old_line not in txt:
        raise RuntimeError("environ_has_token raw anchor missing")
    cp.write_text(txt.replace(old_line, new_line, 1))
    helper = subprocess.Popen([APY, "-B", "-c", "import time; time.sleep(120)"])
    env11 = base_env({"A4_TEST_HANG_ENVIRON_PID": str(helper.pid),
                      "A4_WATCHDOG_MARGIN_SECONDS": "10",
                      "A4_WATCHDOG_GRACE_SECONDS": "2",
                      "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "2",
                      "A4_BACKSTOP_STALE_SECONDS": "1.5",
                      "A4_BACKSTOP_POLL_SECONDS": "0.1",
                      "A4_BACKSTOP_KILL_WAIT_SECONDS": "0.5",
                      "A4_BACKSTOP_SCAN_TIMEOUT_SECONDS": "0.5",
                      "A4_BACKSTOP_REFRESH_SECONDS": "0.5"})
    pins11 = read_json(root11 / "pins-full.json")
    pins11["limits"]["pair_hours_first"] = (10 + 40) / 3600.0
    write_json(root11 / "pins-full.json", pins11)
    out11 = start(root11, env11)
    token11 = token_of(root11)
    os.kill(out11["watchdog"]["pid"], signal.SIGKILL)
    limit11 = root11 / "pair-hours-limit.json"
    ok_wait11 = wait_for(lambda: limit11.is_file(), timeout=10)
    doc11 = read_json(limit11) if ok_wait11 else {}
    time.sleep(0.5)
    gone11 = all(not alive(x["pid"]) for x in out11["services"]) and not alive(out11["watchdog"]["pid"])
    check("11_hanging_scan_survivors_and_known_gone",
          ok_wait11 and doc11.get("status") == "survivors"
          and gone11 and helper.poll() is None
          and any(s.get("scan_error") for s in doc11.get("survivors", [])),
          {"status": doc11.get("status"), "gone": gone11, "helper_alive": helper.poll() is None,
           "survivors": doc11.get("survivors"), "trigger": doc11.get("trigger")})
except Exception as exc:
    check("11_exception", False, repr(exc))
finally:
    if helper is not None:
        try: helper.kill()
        except Exception: pass
    cleanup(root11)

print(json.dumps({"ok": all(v["ok"] for v in results.values()),
                  "checks": results}, indent=1, sort_keys=True))
sys.exit(0 if all(v["ok"] for v in results.values()) else 1)
