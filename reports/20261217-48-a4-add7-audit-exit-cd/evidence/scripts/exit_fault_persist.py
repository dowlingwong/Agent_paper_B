#!/home/dwong/anaconda3/bin/python3
"""Addendum 9 exit test (2): fault_persist passes if survivors are named or the cutoff ended all; worker dead by its own heartbeat."""
from __future__ import annotations
import hashlib, json, os, shutil, signal, socket, subprocess, sys, time
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
PY = sys.executable
if WORK.exists(): shutil.rmtree(WORK)
WORK.mkdir(parents=True)
ROOT = WORK / "root"
ROOT.mkdir()
(ROOT / "scripts").mkdir()
(ROOT / "service-records").mkdir()
(ROOT / "lease-records").mkdir()
for p in (STAGE / "scripts").glob("*"):
    if p.is_file():
        shutil.copy2(p, ROOT / "scripts" / p.name); (ROOT / "scripts" / p.name).chmod(0o755)
shutil.copy2(STAGE / "a4_job.py", ROOT / "a4_job.py")

FUZZY = '''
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
def patch_common(path: Path):
    txt = path.read_text()
    anchor = 'LOCAL_INTERPRETER = "/usr/bin/python3"\n'
    assert anchor in txt
    txt = txt.replace(anchor, anchor + FUZZY, 1)
    old = '        stat = Path(f"/proc/{pid}/stat").read_bytes()\n'
    assert old in txt
    txt = txt.replace(old, '        if _test_fault(pid, "stat"):\n            raise PermissionError("injected unreadable stat")\n' + old, 1)
    old = '        raw = Path(f"/proc/{int(pid)}/environ").read_bytes()\n'
    assert old in txt
    txt = txt.replace(old, '        if _test_fault(int(pid), "environ"):\n            raise PermissionError("injected unreadable environ")\n' + old, 1)
    lines = txt.splitlines(keepends=True); out=[]; injected=False
    for line in lines:
        if ('owner = os.stat(f"/proc/{pid}").st_uid' in line
                or 'return os.stat(f"/proc/{int(pid)}").st_uid == int(uid)' in line):
            indent = line[:len(line)-len(line.lstrip())]
            out.append(indent + 'if _test_fault(pid, "owner"):\n')
            out.append(indent + '    raise PermissionError("injected unreadable owner")\n')
            injected=True
        out.append(line)
    assert injected
    path.write_text("".join(out))
patch_common(ROOT / "scripts" / "allocation_common.py")

FAKE_SVC = r'''
import http.server, sys
port = int(sys.argv[1])
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        b = b'{"ok": true, "digest": "test-digest"}'
        self.send_response(200); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def log_message(self,*a): pass
http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
'''
(ROOT / "fake_svc.py").write_text(FAKE_SVC)
def free_port():
    s=socket.socket(); s.bind(("127.0.0.1",0)); p=s.getsockname()[1]; s.close(); return p
pp, sp = free_port(), free_port()
while sp == pp: sp = free_port()
pins = {
    "a4_test_margin_override": True,
    "limits": {"pair_hours_first": 8.0/3600.0, "pair_hours_retry": 0.0, "audit_cpu_hours": 4.3},
    "runtime": {
        "proposer_service_argv": [PY, str(ROOT / "fake_svc.py"), str(pp)],
        "sidecar_service_argv": [PY, str(ROOT / "fake_svc.py"), str(sp)],
        "proposer_health_url": f"http://127.0.0.1:{pp}/health",
        "sidecar_health_url": f"http://127.0.0.1:{sp}/health",
    },
    "a4_pins": {"sidecar": {"url": f"http://127.0.0.1:{sp}"}},
}
(ROOT / "pins-full.json").write_text(json.dumps(pins, indent=1, sort_keys=True)+"\n")
(ROOT / "clientdeps").mkdir()
(ROOT / "clientdeps" / "dummy.txt").write_text("test\n")
(ROOT / "clientdeps.sha256").write_text(hashlib.sha256(b"test\n").hexdigest()+"  clientdeps/dummy.txt\n")

WORKER = r'''#!/home/dwong/anaconda3/bin/python3
import json, os, signal, sys, time
from pathlib import Path
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
    signal.signal(s, signal.SIG_IGN)
os.setsid()
hb = Path(sys.argv[1]); pidf = Path(sys.argv[2])
pidf.write_text(str(os.getpid()))
last = 0.0
while True:
    x=0
    for i in range(30000): x += i*i
    now=time.time()
    if now-last >= 0.05:
        tmp=hb.with_name(hb.name+".tmp")
        tmp.write_text(json.dumps({"epoch": now, "cpu": time.process_time(), "pid": os.getpid()})+"\n")
        os.replace(tmp, hb); last=now
'''
(ROOT / "worker.py").write_text(WORKER); (ROOT / "worker.py").chmod(0o755)
HB = ROOT / "worker_heartbeat.json"; PIDF = ROOT / "worker.pid"
FAULT_PIDS = ROOT / "fault.pids"; FAULT_COUNT = ROOT / "fault.count"
FAULT_PIDS.write_text(""); FAULT_COUNT.write_text("100000")

def rj(p): return json.loads(Path(p).read_text()) if Path(p).is_file() else None
def alive(pid):
    try:
        raw=Path(f"/proc/{int(pid)}/stat").read_bytes(); st=raw[raw.rindex(b")")+2:].split()[0].decode()
        return st not in ("Z","X")
    except Exception: return False
results={}
def check(n,c,d=None):
    results[n]={"ok":bool(c),"detail":d}; print(("PASS " if c else "FAIL ")+n+("" if c else f" {d}"), flush=True)

env = os.environ.copy()
env.update({
    "PATH": f"{os.path.dirname(PY)}:{env.get('PATH','')}",
    "PYTHONDONTWRITEBYTECODE": "1",
    "A4_WATCHDOG_MARGIN_SECONDS": "3.0",
    "A4_WATCHDOG_GRACE_SECONDS": "0.6",
    "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.6",
    "A4_WATCHDOG_JOB_KILL_WAIT_SECONDS": "0.3",
    "A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS": "0.3",
    "A4_WATCHDOG_COPY_TIMEOUT_SECONDS": "10.0",
    "A4_BACKSTOP_STALE_SECONDS": "1.0",
    "A4_BACKSTOP_KILL_WAIT_SECONDS": "10.0",
    "A4_BACKSTOP_POLL_SECONDS": "0.05",
    "A4_BACKSTOP_SCAN_TIMEOUT_SECONDS": "5.0",
    "A4_BACKSTOP_COPY_TIMEOUT_SECONDS": "10.0",
    "A4_BACKSTOP_REFRESH_SECONDS": "3600",
    "A4_TEST_FAULT_PIDS": str(FAULT_PIDS),
    "A4_TEST_FAULT_COUNT_FILE": str(FAULT_COUNT),
})
env.pop("A4_SCOPE_UNIT", None)
t0=time.time()
p=subprocess.run(["bash", str(ROOT/"scripts/start_services.sh")], env=env, capture_output=True, text=True, timeout=60)
if p.returncode != 0:
    check("start_services", False, {"rc":p.returncode,"out":p.stdout[-500:],"err":p.stderr[-500:]})
    out={}
else:
    out=json.loads(p.stdout)
    check("start_services", True, {"watchdog":out.get("watchdog",{}).get("pid")})
# scope record for cutoff
recs=sorted((ROOT/"lease-records").glob("allocation-scope-*.json"))
rec=rj(recs[-1]) if recs else {}
cutoff=float(rec.get("started_epoch",0))+float(rec.get("seconds",0))
check("start_services_scope_short", bool(rec) and rec.get("margin_seconds")==3.0 and abs(float(rec.get("seconds",-1))-6.8)<0.2, {"record":rec})
# worker in its own pair-hours scope with same cutoff
worker_scope = subprocess.Popen(["/usr/bin/python3","-B",str(ROOT/"scripts/allocation_scope.py"), str(ROOT), str(ROOT/"worker.py"), str(HB), str(PIDF)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
end=time.monotonic()+5
while time.monotonic()<end and not PIDF.is_file(): time.sleep(0.05)
wpid=int(PIDF.read_text()) if PIDF.is_file() else None
if wpid:
    FAULT_PIDS.write_text(str(wpid))
    FAULT_COUNT.write_text("100000")
end=time.monotonic()+5
while time.monotonic()<end and not HB.is_file(): time.sleep(0.05)
hb0=rj(HB) or {}
check("worker_started_in_scope", bool(wpid) and alive(wpid) and float(hb0.get("epoch",0))>0, {"pid":wpid,"hb":hb0})
# kill watchdog -> backstop watchdog_lost, persistent faults on worker pid
wd=(out.get("watchdog") or {}).get("pid")
if wd:
    try: os.kill(int(wd), signal.SIGKILL)
    except OSError: pass
# worker scope record has its own cutoff; use the later of the two cutoffs
worker_rec=None
for r in sorted((ROOT/"lease-records").glob("allocation-scope-*.json")):
    try:
        d=rj(r)
        if d and str(d.get("script","")).endswith("worker.py"):
            worker_rec=d
    except Exception: pass
cutoff_worker=float(worker_rec.get("started_epoch",cutoff))+float(worker_rec.get("seconds",0)) if worker_rec else cutoff
final_cutoff=max(cutoff, cutoff_worker)
wait=max(0.0, final_cutoff + 3.0 - time.time())
if wait>0: time.sleep(wait)
hb_last=rj(HB) or {}
gone={"worker": not alive(wpid)} if wpid else {}
for svc in out.get("services",[]):
    gone[svc.get("service")] = not alive(svc.get("pid"))
for k in ("watchdog","backstop"):
    pid=(out.get(k) or {}).get("pid")
    if pid: gone[k]=not alive(pid)
check("worker_heartbeat_stopped_at_cutoff",
      float(hb_last.get("epoch",0)) <= final_cutoff + 2.0 and (not wpid or not alive(wpid)),
      {"last":hb_last,"cutoff_start_scope":cutoff,"cutoff_worker":cutoff_worker,"final_cutoff":final_cutoff,"wpid":wpid,"alive":alive(wpid) if wpid else None})
check("all_services_gone_at_cutoff", bool(gone) and all(gone.values()), {"gone":gone})
limit_root=rj(ROOT/"pair-hours-limit.json")
survivors_named = bool(limit_root and limit_root.get("status")=="survivors" and limit_root.get("unknown_processes"))
cutoff_ended_all = (limit_root is None or not limit_root.get("status")=="survivors") and all(gone.values())
check("fault_persist_expected_end_state", survivors_named or cutoff_ended_all,
      {"root_limit_status": (limit_root or {}).get("status"),
       "unknown_processes": bool((limit_root or {}).get("unknown_processes")),
       "survivors_named":survivors_named,"cutoff_ended_all":cutoff_ended_all,
       "limit_root": limit_root})
try:
    subprocess.run(["bash",str(ROOT/"scripts/stop_services.sh")], env=env, capture_output=True, text=True, timeout=60)
except Exception: pass
for pid in [wpid]+[svc.get("pid") for svc in out.get("services",[])]+[ (out.get(k) or {}).get("pid") for k in ("watchdog","backstop")]:
    if pid:
        try: os.kill(int(pid), signal.SIGKILL)
        except OSError: pass
res={"ok":all(v["ok"] for v in results.values()),"checks":results}
(WORK/"result.json").write_text(json.dumps(res,indent=1,sort_keys=True)+"\n")
print(json.dumps({"ok":res["ok"],"failed":[k for k,v in results.items() if not v["ok"]]}))
raise SystemExit(0 if res["ok"] else 1)
