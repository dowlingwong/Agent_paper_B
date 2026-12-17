#!/home/dwong/anaconda3/bin/python3
"""Addendum 7A audit CPU scope plant (synthetic roots only, deepthought2)."""
from __future__ import annotations
import hashlib, json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

STAGE = Path(sys.argv[1]).resolve()
WORK = Path(sys.argv[2]).resolve()
PY = sys.executable
if WORK.exists():
    shutil.rmtree(WORK)
WORK.mkdir(parents=True)

results = {}
def check(name, cond, detail=None):
    results[name] = {"ok": bool(cond), "detail": detail}
    print(("PASS " if cond else "FAIL ") + name + ("" if cond else f" {detail}"), flush=True)

def rj(p): return json.loads(Path(p).read_text())
def wj(p, o):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,indent=1,sort_keys=True)+"\n")
def alive(pid):
    try:
        raw=Path(f"/proc/{int(pid)}/stat").read_bytes()
        state=raw[raw.rindex(b")")+2:].split()[0].decode()
        return state not in ("Z","X")
    except Exception: return False
def wait_for(pred, timeout=30, interval=0.05):
    end=time.monotonic()+timeout
    while time.monotonic()<end:
        if pred(): return True
        time.sleep(interval)
    return False

STUB = r'''#!/home/dwong/anaconda3/bin/python3
import json, os, signal, subprocess, sys, time
from pathlib import Path
root = Path(__file__).resolve().parent
unit = os.environ.get("A4_SCOPE_UNIT", "")
cg = Path("/proc/self/cgroup").read_bytes().decode("utf-8", "replace").splitlines()
ok = bool(unit) and any((l.split(":", 2)[2] if l.count(":") >= 2 else "").endswith("/" + unit) for l in cg)
(root / "stub_called.json").write_text(json.dumps({"unit": unit, "cgroup_ok": ok, "argv": sys.argv[1:]}, sort_keys=True)+"\n")
if not ok:
    print("STOP: stub self-check failed", file=sys.stderr); raise SystemExit(2)
if os.environ.get("A4_PLANT_SLEEP") == "1":
    time.sleep(0.1)
    raise SystemExit(0)
# cutoff plant: start runner, wait for pids, kill guard, stop runner, stay in scope
runner = subprocess.Popen([sys.executable, "-B", str(root / "runner.py"), str(root)])
pidsf = root / "plant_pids.json"
wait_for = time.monotonic() + 10.0
while time.monotonic() < wait_for and not pidsf.is_file():
    time.sleep(0.05)
if not pidsf.is_file():
    print("STOP: runner did not write pids", file=sys.stderr); raise SystemExit(2)
pids = json.loads(pidsf.read_text())
os.kill(int(pids["guard"]), signal.SIGKILL)
os.kill(int(pids["runner"]), signal.SIGSTOP)
(root / "plant_armed.json").write_text(json.dumps({"guard_killed": int(pids["guard"]), "runner_stopped": int(pids["runner"]), "pids": pids}, sort_keys=True)+"\n")
while True:
    time.sleep(1)
'''

RUNNER = r'''#!/home/dwong/anaconda3/bin/python3
import json, subprocess, sys, time
from pathlib import Path
root = Path(sys.argv[1])
guard = subprocess.Popen([sys.executable, "-B", "-c", "import time; time.sleep(300)"])
fit = subprocess.Popen([sys.executable, "-B", str(root / "fit.py"), str(root)])
pids = {"runner": __import__("os").getpid(), "guard": guard.pid, "fit": fit.pid}
(root / "runner_pids.json").write_text(json.dumps(pids)+"\n")
# fit writes busy pid into plant_pids.json; wait for it and merge
end = time.monotonic() + 10.0
while time.monotonic() < end:
    p = root / "fit_pids.json"
    if p.is_file():
        try:
            d = json.loads(p.read_text())
            if d.get("busy"):
                pids["busy"] = d["busy"]
                (root / "plant_pids.json").write_text(json.dumps(pids)+"\n")
                break
        except Exception:
            pass
    time.sleep(0.05)
while True:
    time.sleep(1)
'''

FIT = r'''#!/home/dwong/anaconda3/bin/python3
import json, subprocess, sys, time
from pathlib import Path
root = Path(sys.argv[1])
busy = subprocess.Popen([sys.executable, "-B", str(root / "busy.py"), str(root)])
(root / "fit_pids.json").write_text(json.dumps({"fit": __import__("os").getpid(), "busy": busy.pid})+"\n")
while True:
    time.sleep(1)
'''

BUSY = r'''#!/home/dwong/anaconda3/bin/python3
import json, os, signal, sys, time
from pathlib import Path
root = Path(sys.argv[1])
for s in (signal.SIGTERM, signal.SIGHUP, signal.SIGINT):
    signal.signal(s, signal.SIG_IGN)
os.setsid()
hb = root / "busy_heartbeat.json"
last_write = 0.0
while True:
    x = 0
    for i in range(60000):
        x += i * i
    now = time.time()
    if now - last_write >= 0.05:
        cpu = time.process_time()
        tmp = hb.with_name(hb.name + ".tmp")
        tmp.write_text(json.dumps({"epoch": now, "cpu": cpu, "pid": os.getpid()})+"\n")
        os.replace(tmp, hb)
        last_write = now
'''

def setup_root(name, audit_hours):
    root = WORK / name
    root.mkdir(parents=True)
    (root / "scripts").mkdir()
    for f in ("allocation_scope.py", "run_audit.sh"):
        shutil.copy2(STAGE / "scripts" / f, root / "scripts" / f)
        (root / "scripts" / f).chmod(0o755)
    for name_, txt in (("launch_wrapper.py", STUB), ("runner.py", RUNNER), ("fit.py", FIT), ("busy.py", BUSY)):
        p = root / name_; p.write_text(txt); p.chmod(0o755)
    wj(root / "pins-full.json", {
        "a4_test_margin_override": True,
        "limits": {"pair_hours_first": 25.1, "pair_hours_retry": 2.5,
                   "audit_cpu_hours": audit_hours},
    })
    (root / "lease-records").mkdir()
    return root

# ---- Case A: cutoff ends SIGSTOPped runner, killed guard and setsid busy child
allow_s = 8.0
root = setup_root("cutoff", allow_s / 3600.0)
env = os.environ.copy(); env.pop("A4_SCOPE_UNIT", None)
t0 = time.time()
proc = subprocess.Popen(["bash", str(root / "scripts" / "run_audit.sh"), "test-audit-cutoff",
                         "--forecast-digests-commit", "0"*40 + ":reports/x.json"],
                        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
recs = sorted((root / "lease-records").glob("allocation-scope-*.json"))
ok_rec = wait_for(lambda: bool(sorted((root / "lease-records").glob("allocation-scope-*.json"))), timeout=10)
rec_path = sorted((root / "lease-records").glob("allocation-scope-*.json"))[-1] if ok_rec else None
rec = rj(rec_path) if rec_path else {}
check("cutoff_scope_record", ok_rec and rec.get("mode") == "audit"
      and abs(float(rec.get("seconds", -1)) - allow_s) < 2.0,
      {"record": rec})
cutoff_epoch = float(rec.get("started_epoch", 0)) + float(rec.get("seconds", 0))
armed = wait_for(lambda: (root / "plant_armed.json").is_file() and (root / "busy_heartbeat.json").is_file(), timeout=15)
hb_at_arm = rj(root / "busy_heartbeat.json") if armed else {}
pids = rj(root / "plant_pids.json") if (root / "plant_pids.json").is_file() else {}
check("plant_armed_and_busy", armed and alive(pids.get("busy", 0)) and float(hb_at_arm.get("cpu", 0)) >= 0,
      {"armed": armed, "pids": pids, "hb_at_arm": hb_at_arm})
# wait until cutoff + 3s
wait_s = max(0.0, cutoff_epoch + 3.0 - time.time())
time.sleep(wait_s)
try:
    proc.wait(timeout=5)
except Exception:
    try: proc.kill()
    except Exception: pass
hb_last = rj(root / "busy_heartbeat.json") if (root / "busy_heartbeat.json").is_file() else {}
gone = {k: (not alive(v)) for k, v in pids.items() if v}
check("all_plant_processes_gone_at_cutoff", bool(pids) and all(gone.values()), {"gone": gone, "pids": pids})
check("busy_heartbeat_stopped_at_cutoff",
      float(hb_last.get("epoch", 0)) <= cutoff_epoch + 2.5,
      {"last": hb_last, "cutoff_epoch": cutoff_epoch})
check("busy_child_cpu_within_allowance",
      float(hb_last.get("cpu", 0)) <= allow_s + 1.5 and float(hb_last.get("cpu", 0)) > 0.5,
      {"cpu": hb_last.get("cpu"), "allowance": allow_s})
# scope unit gone
unit = rec.get("unit", "")
u_out = subprocess.run(["systemctl", "--user", "is-active", unit], capture_output=True, text=True).stdout.strip()
check("no_scope_left_over", u_out in ("inactive", "failed", "unknown", ""), {"unit": unit, "state": u_out})

# ---- Case B: repeat gets allowance minus used seconds
root2 = setup_root("repeat", allow_s / 3600.0)
prior = root2 / "audit" / "prior-audit"
prior.mkdir(parents=True)
wj(prior / "audit_records.json", {"audit_cpu": {"used_child_cpu_seconds": 3.0}, "audit_fits": {"used": 10}})
env2 = os.environ.copy(); env2.pop("A4_SCOPE_UNIT", None); env2["A4_PLANT_SLEEP"] = "1"
p2 = subprocess.run(["bash", str(root2 / "scripts" / "run_audit.sh"), "test-audit-repeat",
                     "--forecast-digests-commit", "0"*40 + ":reports/x.json",
                     "--prior-audit-dir", str(prior)],
                    env=env2, capture_output=True, text=True, timeout=30)
rec2s = sorted((root2 / "lease-records").glob("allocation-scope-*.json"))
rec2 = rj(rec2s[-1]) if rec2s else {}
check("repeat_scope_seconds_minus_used",
      p2.returncode == 0 and rec2.get("mode") == "audit"
      and abs(float(rec2.get("used_audit_cpu_seconds", -1)) - 3.0) < 1e-6
      and abs(float(rec2.get("seconds", -1)) - (allow_s - 3.0)) < 1e-3,
      {"rc": p2.returncode, "record": rec2, "stderr": p2.stderr[-300:]})

# ---- Case C: exhausted allowance refused before any fit
root3 = setup_root("refused", allow_s / 3600.0)
prior3 = root3 / "audit" / "prior-audit"
prior3.mkdir(parents=True)
wj(prior3 / "audit_records.json", {"audit_cpu": {"used_child_cpu_seconds": allow_s}, "audit_fits": {"used": 10}})
env3 = os.environ.copy(); env3.pop("A4_SCOPE_UNIT", None); env3["A4_PLANT_SLEEP"] = "1"
p3 = subprocess.run(["bash", str(root3 / "scripts" / "run_audit.sh"), "test-audit-refused",
                     "--forecast-digests-commit", "0"*40 + ":reports/x.json",
                     "--prior-audit-dir", str(prior3)],
                    env=env3, capture_output=True, text=True, timeout=30)
check("exhausted_allowance_refused_before_fit",
      p3.returncode != 0 and "STOP: audit allocation scope refused" in p3.stderr
      and not (root3 / "stub_called.json").exists()
      and not list((root3 / "lease-records").glob("allocation-scope-*.json")),
      {"rc": p3.returncode, "stderr": p3.stderr[-500:], "stub": (root3 / "stub_called.json").is_file()})

out = {"ok": all(v["ok"] for v in results.values()), "checks": results}
(WORK / "result.json").write_text(json.dumps(out, indent=1, sort_keys=True)+"\n")
print(json.dumps({"ok": out["ok"], "failed": [k for k,v in results.items() if not v["ok"]]}))
raise SystemExit(0 if out["ok"] else 1)
