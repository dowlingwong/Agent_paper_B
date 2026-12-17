#!/home/dwong/anaconda3/bin/python3
"""Addendum 9 exit test (1): planted_descendant with production copy limits (10 s), margin leaving >=30 s, local-record fallback."""
from __future__ import annotations
import hashlib, importlib.util, json, os, shutil, signal, subprocess, sys, time
from pathlib import Path

OLD_BASE = Path("/var/tmp/pbc-20261217-48-add6-v9full-a1")
WORK = Path(sys.argv[1]).resolve()
STAGE = Path("/var/tmp/pbc-20261217-48-add7-staging")
PY = sys.executable
if WORK.exists(): shutil.rmtree(WORK)
WORK.mkdir(parents=True)
BASE = WORK / "base"
BASE.mkdir()
# copy only the fixture parts needed (root, deploy, fakebin, fake_server, fake_model, sidecar-pin)
for name in ("deploy","fakebin","sidecar-pin"):
    shutil.copytree(OLD_BASE/name, BASE/name, symlinks=True)
for name in ("fake_server","fake_model.gguf"):
    shutil.copy2(OLD_BASE/name, BASE/name)
shutil.copytree(OLD_BASE/"root", BASE/"root", symlinks=True)
ROOT = BASE/"root"
# clean previous state dirs in the copy
for d in ("batch-output","audit","start-checks","lease-records","service-records","service-logs","r1_locks","durable-copy","publication-list.json","summary.json","forecast-digests.json","pair-hours-limit.json","planted-descendant.json","allocation-token","shim_usage.jsonl"):
    p=ROOT/d
    if p.is_dir(): shutil.rmtree(p)
    elif p.exists(): p.unlink()
# replace scripts with final add7 scripts where relevant
for f in ("allocation_scope.py","run_audit.sh"):
    shutil.copy2(STAGE/"scripts"/f, ROOT/"scripts"/f); (ROOT/"scripts"/f).chmod(0o755)
# rewrite old base path to new base in text files under ROOT (scripts/pins/launcher) and deploy sitecustomize not needed
old_s=str(OLD_BASE); new_s=str(BASE)
rewrite = list((ROOT / "scripts").glob("*.sh")) + [
    ROOT / "launch_wrapper.py", ROOT / "pins-full.json", ROOT / "pins-first-pair.json",
]
for p in rewrite:
    if p.is_file():
        txt = p.read_text()
        if old_s in txt:
            p.write_text(txt.replace(old_s, new_s))
# launch_wrapper allowlist: replace old roots list with new root only (full runner patched allowlist was old ROOT/COPYB strings already replaced)
for p in (ROOT/"scripts").glob("*.sh"): p.chmod(0o755)
for f in ("a4_job.py","a4_start_check.py","lease_runner.py","launch_wrapper.py"): (ROOT/f).chmod(0o755)
# at-rest observed fixture (fresh lease state), as in the full rehearsal setup
observed = {
    "model": "NVIDIA L40S", "proposer_model": "gemma4_31b", "memory_check": "pass",
    "lease": False, "gpu_uuid": "GPU-TEST-PROPOSER", "driver": "570.211.01",
    "memory_total": 46068, "memory_free": 31000, "other_processes_start": 0,
    "other_processes_end": 0, "request": "scripted temp test", "scope": "tier-2 temp test",
    "environment_freeze": "fake", "host_class": "deepthought2",
    "lease_path": str(ROOT / "r1_locks" / "GPU-TEST-PROPOSER.lock"),
    "chunk_start_utc": "2026-12-16T00:00:00Z",
}
(ROOT / "observed.json").write_text(json.dumps(observed, indent=1, sort_keys=True) + "\n")

# set short pair-hours allowance and test marker
sys.path.insert(0, str(ROOT))
spec=importlib.util.spec_from_file_location("a4_job_exit", ROOT/"a4_job.py")
AJ=importlib.util.module_from_spec(spec); spec.loader.exec_module(AJ)
used=float(AJ._used_pair_hours())
margin=50.0
for name in ("pins-full.json","pins-first-pair.json"):
    p=ROOT/name; d=json.loads(p.read_text())
    d["a4_test_margin_override"]=True
    d["limits"]["pair_hours_first"]=used + (margin+6.0)/3600.0
    d["limits"]["pair_hours_retry"]=1e-9
    p.write_text(json.dumps(d,indent=1,sort_keys=True)+"\n")
desc_env={
    "A4_WATCHDOG_MARGIN_SECONDS": str(margin),
    "A4_WATCHDOG_GRACE_SECONDS": "0.5",
    "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.5",
    "A4_WATCHDOG_JOB_KILL_WAIT_SECONDS": "0.2",
    "A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS": "0.2",
    "A4_WATCHDOG_COPY_TIMEOUT_SECONDS": "10.0",
}
env=os.environ.copy()
env.update({
    "PATH": str(BASE/"fakebin")+":"+env.get("PATH",""),
    "PYTHONPATH": str(BASE/"deploy"/"shim"),
    "AR_HARNESS_ROOT": "/ceph/dwong/pbc-20261216-16-a4/harness",
    "PYTHONDONTWRITEBYTECODE": "1",
    "A4_TEST_ROOT": str(ROOT),
    "A4_TEST_HARNESS": "/ceph/dwong/pbc-20261216-16-a4/harness",
})
env.pop("A4_SCOPE_UNIT", None)
env.update(desc_env)
results={}
def check(n,c,d=None):
    results[n]={"ok":bool(c),"detail":d}; print(("PASS " if c else "FAIL ")+n+("" if c else f" {d}"), flush=True)
def rj(p): return json.loads(Path(p).read_text()) if Path(p).is_file() else None
def alive(pid):
    try:
        raw=Path(f"/proc/{int(pid)}/stat").read_bytes(); st=raw[raw.rindex(b")")+2:].split()[0].decode()
        return st not in ("Z","X")
    except Exception: return False
p1=subprocess.run(["bash", str(ROOT/"scripts/start_services.sh")], env=env, capture_output=True, text=True, timeout=120)
if p1.returncode != 0:
    check("start_services", False, {"rc":p1.returncode,"out":p1.stdout[-500:],"err":p1.stderr[-500:]})
    out={}
else:
    out=json.loads(p1.stdout); check("start_services", True, {"watchdog_margin":(out.get("watchdog") or {}).get("margin_seconds")})
local_dir=Path((out.get("watchdog") or {}).get("local_dir") or out.get("local_dir") or "/dev/shm/none")
run_env=dict(env); run_env["A4_TEST_DESCENDANT_HANG"]="1"
p2=subprocess.run(["bash", str(ROOT/"scripts/start_continuation.sh"), "test-job-exit-descendant"], env=run_env, capture_output=True, text=True, timeout=180)
limit_root=ROOT/"pair-hours-limit.json"; limit_local=local_dir/"pair-hours-limit.json"
source=None; doc=None; waited=time.monotonic()+45
while time.monotonic()<waited:
    if limit_root.is_file():
        source="root"; doc=rj(limit_root); break
    if limit_local.is_file():
        # prefer root if it appears when copy finishes; wait small only if root_copy pending
        d=rj(limit_local)
        if isinstance(d,dict) and d.get("root_copy",{}).get("ok"):
            source="local"; doc=d; break
        source="local"; doc=d
    time.sleep(0.2)
if doc is None:
    if limit_root.is_file(): source="root"; doc=rj(limit_root)
    elif limit_local.is_file(): source="local"; doc=rj(limit_local)
check("limit_record_read", doc is not None and source is not None, {"source":source,"root_exists":limit_root.is_file(),"local_exists":limit_local.is_file()})
devnull=doc or {}
jobs=devnull.get("running_jobs",[]); job=jobs[0] if jobs else {}
actions=job.get("actions",[]) or devnull.get("actions",[])
planted=rj(ROOT/"planted-descendant.json") or {}
check("planted_descendant_limit_enforced",
      p2.returncode==-9 and doc is not None and doc.get("status")=="limit_enforced"
      and "TERM_wrapper" in actions and "KILL_wrapper_after_grace" in actions
      and any(a.startswith("KILL_descendant:") for a in actions)
      and job.get("wrapper_gone") is True and job.get("descendants_remaining")==[]
      and devnull.get("job_descendants_remaining")==[]
      and devnull.get("services_remaining")==[]
      and bool(planted.get("pid")) and not alive(planted["pid"]),
      {"rc":p2.returncode,"source":source,"status":doc.get("status") if doc else None,
       "actions":actions,"jobs":len(jobs),"planted":planted,"local_dir":str(local_dir)})
# stop services cleanup
try: subprocess.run(["bash", str(ROOT/"scripts/stop_services.sh")], env=env, capture_output=True, text=True, timeout=60)
except Exception: pass
res={"ok":all(v["ok"] for v in results.values()),"checks":results}
(WORK/"result.json").write_text(json.dumps(res,indent=1,sort_keys=True)+"\n")
print(json.dumps({"ok":res["ok"],"failed":[k for k,v in results.items() if not v["ok"]]}))
raise SystemExit(0 if res["ok"] else 1)
