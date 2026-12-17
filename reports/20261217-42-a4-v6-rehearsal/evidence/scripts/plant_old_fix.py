#!/home/dwong/anaconda3/bin/python3
"""Task 42 plant: run one real audit start with former a4_job.py in a copy of the completed CD root; detector must find metric leak lines. Test seeds only."""
import hashlib,json,os,shutil,subprocess,sys,time
from pathlib import Path
SRC_BASE=Path("/var/tmp/pbc-20261217-42-cases-cd-a3")
SRC_ROOT=SRC_BASE/"root"
BASE=SRC_BASE/"plant-old2"; ROOT=BASE/"root"; OUT=BASE/"out"
BUNDLE=Path("/tmp/pbc-20261217-42-cases-bundle")
PY="/home/dwong/anaconda3/bin/python3"
HARNESS=Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PUB_COMMIT="a7500544a70d4b13825999d2afd605a51a763994"
PUB_REL="reports/20261217-42-rehearsal/forecast-digests.json"
NEW_A4="a205eccd7506fa9da038ec6710713cdc0708567e5a69602b1639d4c302fe6489"
OLD_A4="4f4cb83bcd387202ba7364da77ee6108a8675b1f44aabb9251e8c368acd69efa"
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1<<20),b''): h.update(b)
 return h.hexdigest()
def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
RESULT={"task":"compute/20261217-42","mode":"plant_former_a4_job_real_audit","started_utc":utc(),"checks":{},"failures":[]}
def check(n,c,d=None):
 RESULT["checks"][n]={"ok":bool(c),"detail":d}
 if not c: RESULT["failures"].append(n)
 print(("CHECK PASS " if c else "CHECK FAIL ")+n+("" if c else f": {d}"),flush=True)
def scan(out,root):
 hits=[]; files=0
 for base in (out, root/"service-logs", root/"audit"):
  if not base.is_dir(): continue
  for p in sorted(base.rglob("*")):
   try:
    if p.is_symlink() or not p.is_file(): continue
   except OSError: continue
   rel=p.relative_to(root if base!=out else out).as_posix()
   if base==root/"audit" and ("/scratch/" in "/"+rel or p.suffix not in (".log",".out",".err")): continue
   try: txt=p.read_text(errors="replace")
   except OSError: continue
   files+=1; n1=txt.count("metrics="); n2=txt.count("val_score")
   if n1 or n2: hits.append({"path":rel,"metrics_eq":n1,"val_score":n2})
 return hits,files
def main():
 OUT.mkdir(parents=True,exist_ok=True)
 if ROOT.exists(): shutil.rmtree(ROOT)
 subprocess.run(["cp","-a",str(SRC_ROOT),str(ROOT)],check=True)
 old_root_abs=str(SRC_ROOT)
 shutil.copy2(BUNDLE/"stage30"/"a4_job.former-4f4cb83b.py",ROOT/"a4_job.py"); (ROOT/"a4_job.py").chmod(0o755)
 check("plant_a4_job_former",sha(ROOT/"a4_job.py")==OLD_A4,sha(ROOT/"a4_job.py"))
 # new audit dir must not exist in copied root
 aud=ROOT/"audit"/"test-job-42-old-audit2"
 if aud.exists(): shutil.rmtree(aud)
 # patch copied wrapper allowlist to new root
 wt=(ROOT/"launch_wrapper.py").read_text()
 oldline=f'ALLOWED_DURABLE_ROOTS = ("{old_root_abs}",)'
 assert oldline in wt, wt[:200]
 (ROOT/"launch_wrapper.py").write_text(wt.replace(oldline,f'ALLOWED_DURABLE_ROOTS = ("{ROOT}",)'))
 (ROOT/"launch_wrapper.py").chmod(0o755)
 # patch pins paths old root -> new root and wrapper sha
 for pf in (ROOT/"pins-full.json",ROOT/"pins-first-pair.json"):
  raw=pf.read_text().replace(str(SRC_ROOT),str(ROOT))
  doc=json.loads(raw)
  doc["launch_wrapper"]={"path":str(ROOT/"launch_wrapper.py"),"sha256":sha(ROOT/"launch_wrapper.py")}
  doc["lease_runner"]={"path":str(ROOT/"lease_runner.py"),"sha256":sha(ROOT/"lease_runner.py")}
  pf.write_text(json.dumps(doc,indent=1,sort_keys=True,allow_nan=False)+"\n")
 # observations at rest path maybe refers old root; copy file exists; write observed path already copied
 start=next(s for s in json.loads((ROOT/"roster.json").read_text())["starts"] if s["task"]=="digits_mlp")
 attempts=[ROOT/"batch-output"/"attempts"/start["campaign_id"]/a/"attempt-01" for a in start["arm_order"]]
 env=os.environ.copy(); env.update({"PATH":str(BASE/"fakebin")+":"+env.get("PATH",""),
    "AR_HARNESS_ROOT":str(HARNESS),"PYTHONDONTWRITEBYTECODE":"1"})
 env.pop("PYTHONPATH",None)
 # create fakebin just in case
 fb=BASE/"fakebin"; fb.mkdir(exist_ok=True)
 shutil.copy2(ROOT/"scripts"/"../../root/launch_wrapper.py", ROOT/"launch_wrapper.py") if False else None
 cmd=["bash",str(ROOT/"scripts"/"run_audit.sh"),"test-job-42-old-audit2",
      "--forecast-digests-commit",f"{PUB_COMMIT}:{PUB_REL}",
      "--campaign",str(attempts[0]),"--campaign",str(attempts[1])]
 t0=time.monotonic(); p=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=2400)
 (OUT/"old_audit2.out").write_text(p.stdout); (OUT/"old_audit2.err").write_text(p.stderr)
 ad=ROOT/"audit"/"test-job-42-old-audit2"
 adoc=json.loads((ad/"out"/"audit_records.json").read_text()) if (ad/"out"/"audit_records.json").is_file() else None
 afits=(adoc or {}).get("audit_fits",{})
 check("old_audit_real_complete",p.returncode==0 and adoc is not None and adoc.get("status")=="COMPLETE"
       and afits.get("planned")==30 and afits.get("used")==30,
       {"rc":p.returncode,"status":(adoc or {}).get("status"),"fits":afits,"stderr_tail":p.stderr[-500:]})
 hits,files=scan(OUT,ROOT)
 check("plant_old_detector_finds_leak",bool(hits) and any(h.get("metrics_eq",0)>0 for h in hits),
       {"scanned_files":files,"hits":hits[:10]})
 RESULT["hours_elapsed"]=round(time.monotonic()-t0,2)
 RESULT["old_a4_job_sha256"]=sha(ROOT/"a4_job.py")
 RESULT["audit_records_sha256"]=sha(ad/"out"/"audit_records.json") if (ad/"out"/"audit_records.json").is_file() else None
 try: subprocess.run(["bash",str(ROOT/"scripts"/"stop_services.sh")],env=env,capture_output=True,timeout=60)
 except Exception: pass
 return 0
if __name__=="__main__":
 try: rc=main()
 except Exception as e:
  RESULT["failures"].append("exception"); RESULT["exception"]=f"{type(e).__name__}: {e}"
  import traceback; traceback.print_exc(); rc=1
 finally:
  RESULT["finished_utc"]=utc(); RESULT["ok"]=not RESULT["failures"]
  (BASE/"result.json").write_text(json.dumps(RESULT,indent=1,sort_keys=True)+"\n")
  print(f"RESULT ok={RESULT['ok']} failures={RESULT['failures']}",flush=True)
 raise SystemExit(0 if RESULT.get("ok") else 1)
