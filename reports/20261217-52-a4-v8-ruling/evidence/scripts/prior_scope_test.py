#!/home/dwong/anaconda3/bin/python3
"""Card -52 A test: audit repeat refuses while an earlier run_audit scope lives; admitted with remainder after end; unreadable record refuses."""
from __future__ import annotations
import json, os, shutil, subprocess, sys, time
from pathlib import Path
STAGE=Path(sys.argv[1]).resolve(); WORK=Path(sys.argv[2]).resolve(); PY=sys.executable
if WORK.exists(): shutil.rmtree(WORK)
WORK.mkdir(parents=True)
results={}
def check(n,c,d=None):
    results[n]={"ok":bool(c),"detail":d}; print(("PASS " if c else "FAIL ")+n+("" if c else f" {d}"),flush=True)
def wj(p,o): p=Path(p); p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(o,indent=1,sort_keys=True)+"\n")
def rj(p): return json.loads(Path(p).read_text())
STUB='''#!/home/dwong/anaconda3/bin/python3
import json,os,sys
from pathlib import Path
root=Path(__file__).resolve().parent
unit=os.environ.get("A4_SCOPE_UNIT","")
cg=Path("/proc/self/cgroup").read_bytes().decode("utf-8","replace").splitlines()
ok=bool(unit) and any((l.split(":",2)[2] if l.count(":")>=2 else "").endswith("/"+unit) for l in cg)
(root/"stub_called.json").write_text(json.dumps({"unit":unit,"cgroup_ok":ok,"argv":sys.argv[1:]})+"\\n")
raise SystemExit(0 if ok else 2)
'''
def setup_root(name,audit_hours):
    root=WORK/name; root.mkdir(parents=True); (root/"scripts").mkdir(); (root/"lease-records").mkdir()
    for f in ("allocation_scope.py","run_audit.sh"):
        shutil.copy2(STAGE/"scripts"/f, root/"scripts"/f); (root/"scripts"/f).chmod(0o755)
    p=root/"launch_wrapper.py"; p.write_text(STUB); p.chmod(0o755)
    wj(root/"pins-full.json", {"a4_test_margin_override":True,"limits":{"pair_hours_first":25.1,"pair_hours_retry":2.5,"audit_cpu_hours":audit_hours}})
    return root
def scope_state(unit):
    p=subprocess.run(["systemctl","--user","is-active",unit],capture_output=True,text=True)
    return p.stdout.strip(),p.returncode
allow=8.0
root=setup_root("root1",allow/3600.0)
prior=root/"audit"/"prior-audit"; prior.mkdir(parents=True)
wj(prior/"audit_records.json",{"audit_cpu":{"used_child_cpu_seconds":3.0},"audit_fits":{"used":10}})
unit_base=f"pbc-a4-run_audit-livetest-{os.getpid()}"
unit=unit_base+".scope"
live=subprocess.Popen(["systemd-run","--user","--scope","--collect","--quiet",f"--unit={unit_base}","-p","RuntimeMaxSec=6","-p","KillSignal=SIGKILL","--","/bin/sleep","60"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
state=None
for _ in range(60):
    state,_rc=scope_state(unit)
    if state=="active": break
    time.sleep(0.1)
check("live_scope_active", state=="active", {"unit":unit,"state":state})
wj(root/"lease-records"/f"allocation-scope-{unit}.json", {"schema":"paperb_a4_allocation_scope/v1","mode":"audit","script":str(root/"scripts"/"run_audit.sh"),"unit":unit,"seconds":6.0,"started_epoch":time.time()})
env=os.environ.copy(); env.pop("A4_SCOPE_UNIT",None)
p1=subprocess.run(["bash",str(root/"scripts"/"run_audit.sh"),"test-refused","--forecast-digests-commit","0"*40+":reports/x.json","--prior-audit-dir",str(prior)],env=env,capture_output=True,text=True,timeout=30)
recs=sorted((root/"lease-records").glob("allocation-scope-*.json"))
check("refused_while_earlier_scope_live",
      p1.returncode==2 and "earlier run_audit scope is still active" in p1.stderr
      and len(recs)==1 and not (root/"stub_called.json").exists(),
      {"rc":p1.returncode,"stderr":p1.stderr[-500:],"records":len(recs)})
# wait until scope ends
ended=False
for _ in range(100):
    state,_rc=scope_state(unit)
    if state=="inactive": ended=True; break
    time.sleep(0.1)
try: live.wait(timeout=2)
except Exception: pass
check("live_scope_ended", ended, {"unit":unit,"state":state})
p2=subprocess.run(["bash",str(root/"scripts"/"run_audit.sh"),"test-after-end","--forecast-digests-commit","0"*40+":reports/x.json","--prior-audit-dir",str(prior)],env=env,capture_output=True,text=True,timeout=30)
recs2=sorted((root/"lease-records").glob("allocation-scope-*.json"))
new=[r for r in recs2 if r.name!=f"allocation-scope-{unit}.json"]
doc=rj(new[-1]) if new else {}
check("admitted_with_remainder_after_end",
      p2.returncode==0 and (root/"stub_called.json").exists() and len(new)==1
      and doc.get("mode")=="audit" and abs(float(doc.get("seconds",-1))-(allow-3.0))<1e-3
      and abs(float(doc.get("used_audit_cpu_seconds",-1))-3.0)<1e-6,
      {"rc":p2.returncode,"new_records":len(new),"record":doc,"stderr":p2.stderr[-300:]})
# unreadable scope record refuses
root2=setup_root("root2",allow/3600.0)
prior2=root2/"audit"/"prior-audit"; prior2.mkdir(parents=True)
wj(prior2/"audit_records.json",{"audit_cpu":{"used_child_cpu_seconds":3.0},"audit_fits":{"used":10}})
(root2/"lease-records"/"allocation-scope-bad.json").write_text("{not json\n")
p3=subprocess.run(["bash",str(root2/"scripts"/"run_audit.sh"),"test-unreadable","--forecast-digests-commit","0"*40+":reports/x.json","--prior-audit-dir",str(prior2)],env=env,capture_output=True,text=True,timeout=30)
recs3=[r for r in (root2/"lease-records").glob("allocation-scope-*.json") if r.name!="allocation-scope-bad.json"]
check("unreadable_scope_record_refused",
      p3.returncode==2 and "scope record unreadable" in p3.stderr and not recs3 and not (root2/"stub_called.json").exists(),
      {"rc":p3.returncode,"stderr":p3.stderr[-400:]})
out={"ok":all(v["ok"] for v in results.values()),"checks":results}
(WORK/"result.json").write_text(json.dumps(out,indent=1,sort_keys=True)+"\n")
print(json.dumps({"ok":out["ok"],"failed":[k for k,v in results.items() if not v["ok"]]}))
raise SystemExit(0 if out["ok"] else 1)
