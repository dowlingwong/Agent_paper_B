#!/home/dwong/anaconda3/bin/python3
"""Task 42 rehearsal cases C/D: real-worker first pair and audit start with silent metrics,
plant with former a4_job.py, audit/summary from root A with its complete digest list,
audit directory copied to B with equal digests. Test seeds only; no production root writes."""
from __future__ import annotations
import copy, hashlib, json, os, re, shutil, socket, subprocess, sys, time
from pathlib import Path

REAL_ROOT=Path(os.environ.get("A4_TEST_REAL_ROOT","/var/tmp/pbc-20261217-42-staging"))
PROD_ROOT=Path("/var/tmp/pbc-20261217-39-a4")
HARNESS=Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS=Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PY="/home/dwong/anaconda3/bin/python3"
BUNDLE=Path(__file__).resolve().parent
BASE=Path(sys.argv[1]).resolve()
RESULT_BASE=BASE
ROOT=BASE/"root"; DEPLOY=BASE/"deploy"; OUT=BASE/"out"
BASE.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
HOST=socket.gethostname().split(".")[0]
OLD_A4=BUNDLE/"stage30"/"a4_job.former-4f4cb83b.py"
NEW_A4=BUNDLE/"stage30"/"a4_job.py"

def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())
def log(m): print(f"[{utc()}] {m}",flush=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def rj(p): return json.loads(Path(p).read_text())
def wj(p,o):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,indent=1,sort_keys=True,allow_nan=False)+"\n")
RESULT={"task":"compute/20261217-42","mode":"rehearsal_cd_real_worker_silence_audit_copy","host":HOST,"base":str(BASE),"started_utc":utc(),"checks":{},"failures":[]}
def check(name,cond,detail=None):
    RESULT["checks"][name]={"ok":bool(cond),"detail":detail}
    if not cond: RESULT["failures"].append(name)
    log(("CHECK PASS " if cond else "CHECK FAIL ")+name+("" if cond else f": {detail}"))
    return bool(cond)
def base_env(extra=None):
    env=os.environ.copy()
    env.update({"PATH":str(BASE/"fakebin")+":"+env.get("PATH",""),
                "AR_HARNESS_ROOT":str(HARNESS),"PYTHONDONTWRITEBYTECODE":"1"})
    env.pop("PYTHONPATH",None)
    if extra: env.update(extra)
    return env
def run(name,cmd,env=None,timeout=2400):
    log(f"RUN {name}: {cmd}")
    p=subprocess.run(cmd,env=env or base_env(),capture_output=True,text=True,timeout=timeout)
    (OUT/f"{name}.out").write_text(p.stdout); (OUT/f"{name}.err").write_text(p.stderr)
    wj(OUT/f"{name}.rc.json",{"cmd":cmd,"rc":p.returncode})
    log(f"DONE {name} rc={p.returncode}")
    return p
def _scan_file(p, label, hits):
    try:
        if p.is_symlink() or not p.is_file(): return 0
        txt=p.read_text(errors="replace")
    except OSError:
        return 0
    n1=txt.count("metrics="); n2=txt.count("val_score")
    if n1 or n2:
        hits.append({"path":label,"metrics_eq":n1,"val_score":n2})
    return 1

def scan_metric_leaks(root,out):
    hits=[]; files=0
    # all captured job stdout/stderr/service/job logs outside campaign record dirs
    dirs=[out, root/"service-logs", root/"audit"]
    for base in dirs:
        if not base.is_dir(): continue
        try: it=sorted(base.rglob("*"))
        except OSError: continue
        for p in it:
            try:
                if p.is_symlink() or not p.is_file(): continue
            except OSError: continue
            try: rel=p.relative_to(out if base==out else root).as_posix()
            except ValueError: rel=str(p)
            if rel.startswith("batch-output/attempts/") or rel.startswith("durable-copy/"): continue
            if base==root/"audit":
                if "/scratch/" in "/"+rel or p.suffix not in (".log",".out",".err"): continue
            files+=_scan_file(p,rel,hits)
    return hits,files

def build_root(dest_root, a4_job_path, base_dir):
    if dest_root.exists(): raise SystemExit(f"refusing existing {dest_root}")
    log(f"copy {REAL_ROOT} -> {dest_root}")
    subprocess.run(["cp","-a",str(REAL_ROOT),str(dest_root)],check=True)
    EXPECTED_CODE=subprocess.check_output(["git","-C",str(dest_root/"src"),"rev-parse","HEAD"],text=True).strip()
    # stage scripts and exact candidate files (a4_job, allocation_common/backstop,
    # pair_hours_watchdog) so the rehearsal never relies on the source copy alone
    for f in ("a4_start_check.py","lease_runner.py","launch_wrapper.py"):
        shutil.copy2(BUNDLE/"stage30"/f,dest_root/f)
    shutil.copy2(a4_job_path,dest_root/"a4_job.py")
    for sname in ("allocation_common.py","allocation_backstop.py","pair_hours_watchdog.py",
                  "allocation_scope.py","start_services.sh","start_first_pair.sh",
                  "start_continuation.sh","resume_after_stop.sh","stop_services.sh"):
        shutil.copy2(BUNDLE/"stage30"/"scripts"/sname,dest_root/"scripts"/sname)
    # scripts
    for s in sorted((dest_root/"scripts").glob("*")):
        if s.is_file(): s.chmod(0o755)
    for f in ("a4_job.py","a4_start_check.py","lease_runner.py","launch_wrapper.py"): (dest_root/f).chmod(0o755)
    for script in sorted((dest_root/"scripts").glob("*.sh")):
        txt=script.read_text()
        for old in (str(REAL_ROOT),"/work/dwong/pbc-20261216-19-a4"):
            if old in txt: txt=txt.replace(old,str(dest_root))
        script.write_text(txt); script.chmod(0o755)
    # deploy files
    dep=base_dir/"deploy"; (dep/"shim").mkdir(parents=True,exist_ok=True)
    for f in ("stub_sidecar_42.py","nvidia_smi.py","loopback_proposer_42.py"):
        shutil.copy2(BUNDLE/"deploy26"/f,dep/f)
    (dep/"stub_sidecar_42.py").chmod(0o755); (dep/"loopback_proposer_42.py").chmod(0o755)
    # patch test wrapper allowlist only
    ALLOWED_PROD='ALLOWED_DURABLE_ROOTS = ("/var/tmp/pbc-20261217-39-a4", "/work/dwong/pbc-20261217-39-a4/campaign-copy")'
    wt=(dest_root/"launch_wrapper.py").read_text()
    assert wt.count(ALLOWED_PROD)==1
    (dest_root/"launch_wrapper.py").write_text(wt.replace(ALLOWED_PROD,f'ALLOWED_DURABLE_ROOTS = ("{dest_root}",)'))
    (dest_root/"launch_wrapper.py").chmod(0o755)
    fakebin=base_dir/"fakebin"; fakebin.mkdir(exist_ok=True)
    shutil.copy2(dep/"nvidia_smi.py",fakebin/"nvidia-smi"); (fakebin/"nvidia-smi").chmod(0o755)
    return EXPECTED_CODE

def setup_fixture(base_dir,root,expected_code):
    global BASE,ROOT,DEPLOY,OUT
    BASE,ROOT,DEPLOY,OUT=base_dir,root,base_dir/"deploy",base_dir/"out"
    OUT.mkdir(parents=True,exist_ok=True)
    fake_model=base_dir/"fake_model.gguf"; fake_model.write_bytes(b"test model bytes task42 cd\n")
    fake_server=base_dir/"fake_server"
    subprocess.run(["gcc","-O2","-o",str(fake_server),str(BUNDLE/"deploy26"/"fake_server_42.c")],check=True)
    fake_server.chmod(0o755)
    sys.path=[p for p in sys.path]
    for p in (str(HARNESS/"src"),str(root/"src"),str(PYDEPS)):
        if p not in sys.path: sys.path.insert(0,p)
    os.environ["AR_HARNESS_ROOT"]=str(HARNESS); os.environ["PYTHONDONTWRITEBYTECODE"]="1"
    from r1.c3 import a4_seed_roster as RS
    from r1.c3 import live_ablation as LA
    from r1.c3.serve import Pin,write_fake_pin
    def free_port():
        s=socket.socket(); s.bind(("127.0.0.1",0)); p=s.getsockname()[1]; s.close(); return p
    prop_port=free_port(); side_port=free_port()
    while side_port==prop_port: side_port=free_port()
    prop_health=f"http://127.0.0.1:{prop_port}/health"; sidecar_health=f"http://127.0.0.1:{side_port}/health"
    fake_sidecar_pin=write_fake_pin(base_dir/"sidecar-pin")
    sc={"url":f"http://127.0.0.1:{side_port}","digest":Pin.load(fake_sidecar_pin).digest}
    roster=RS.build_roster(start_base=13_000_001,audit_base=13_200_001,confirmation_block=(13_100_001,13_100_427),seed=20261222)
    RS.check_roster(roster)
    roster_path=root/"roster.json"; wj(roster_path,roster)
    start=next(s for s in roster["starts"] if s["task"]=="digits_mlp")
    features=list(LA.X_BASE_FEATURES)+list(LA.X_MISSING_INDICATORS)+["mode_is_second"]
    base_features=list(LA.X_BASE_FEATURES); y=[1.0/12.0]*12
    x_payload={"schema":LA.X_MODEL_SCHEMA,"mode":"reduced","reason":"task42 cd fixture",
               "features":features,"base_features":base_features,"modes":["append_only_summary","none"],
               "second_mode":"none","k_neighbors":20,"shrinkage":10,
               "tasks":{"digits_mlp":{"means":[0.0]*len(base_features),"sds":[1.0]*len(base_features),
                                      "ids":["r1"],"X":[[0.0]*len(features)],"Y":[y],"T":y}}}
    x_model=root/"x_model.json"; x_model.write_bytes(json.dumps(x_payload,sort_keys=True,separators=(",",":")).encode()+b"\n")
    observed={"model":"NVIDIA L40S","proposer_model":"gemma4_31b","memory_check":"pass","lease":False,
              "gpu_uuid":"GPU-TEST-PROPOSER","driver":"570.211.01","memory_total":46068,"memory_free":31000,
              "other_processes_start":0,"other_processes_end":0,"request":"task42 cd rehearsal",
              "scope":"tier-2 temp test","environment_freeze":"fake","host_class":HOST,"hostname":HOST,"real_host":HOST,
              "lease_path":str(root/"r1_locks"/"GPU-TEST-PROPOSER.lock"),"chunk_start_utc":"2026-12-16T00:00:00Z"}
    observed_path=root/"observed.json"; wj(observed_path,observed)
    base_pins=rj(REAL_ROOT/"pins-full.json")
    log_path=base_dir/"proposer_requests.log"
    proposer_argv=[str(fake_server),"-m",str(fake_model),"--host","127.0.0.1","--port",str(prop_port),
                   "--alias","gemma4_31b","--log",str(log_path)]
    start_ids=[f"{start['campaign_id']}:{a}" for a in start["arm_order"]]
    def make_pins(first_pair_file):
        doc=copy.deepcopy(base_pins)
        doc["code_commit"]=expected_code
        doc["repo_root"]=str(root/"src"); doc["harness_root"]=str(HARNESS)
        doc["observed_path"]=str(observed_path); doc["durable_root"]=str(root)
        doc["batch_output_root"]=str(root/"batch-output")
        doc.pop("durable_root_storage",None); doc.pop("storage",None)
        doc["launch_wrapper"]={"path":str(root/"launch_wrapper.py"),"sha256":sha(root/"launch_wrapper.py")}
        doc["lease_runner"]={"path":str(root/"lease_runner.py"),"sha256":sha(root/"lease_runner.py")}
        cd_inv=sorted(p.relative_to(root).as_posix() for p in (root/"clientdeps").rglob("*") if p.is_file())
        doc["clientdeps"]={"path":str(root/"clientdeps"),"list_path":str(root/"clientdeps.sha256"),
                           "sha256":sha(root/"clientdeps.sha256"),"file_count":len(cd_inv)}
        doc["audit_data_caches"]["root"]=str(root/"data_cache_20261127T134927Z")
        doc["d3"]["data_cache_root"]=str(root/"data_cache_20261127T134927Z")
        doc["lease_lock_dir"]=str(root/"r1_locks"); doc["lease_record_dir"]=str(root/"lease-records")
        doc["a4_pins"]={"sidecar":{"url":sc["url"],"expected_digest":sc["digest"]},
                        "x_model":{"path":str(x_model),"sha256":sha(x_model)}}
        doc["bindings"]={"x_model":{"path":str(x_model),"sha256":sha(x_model)},
                         "donor_counts":{"path":str(root/"donor_counts_by_cell_and_fold.json"),"sha256":sha(root/"donor_counts_by_cell_and_fold.json")},
                         "folds":{"path":str(root/"folds.json"),"sha256":sha(root/"folds.json")},
                         "seed_registry":{"path":str(roster_path),"sha256":sha(roster_path)}}
        doc["runtime"]={"proposer_model_path":str(fake_model),"proposer_server_path":str(fake_server),
                        "proposer_health_url":prop_health,"sidecar_health_url":sidecar_health,
                        "proposer_service_argv":proposer_argv,
                        "sidecar_service_argv":[PY,"-B",str(DEPLOY/"stub_sidecar_42.py"),str(base_dir),str(side_port),str(root/"src")]}
        d3=doc["d3"]
        d3["proposer"]["base_url"]=f"http://127.0.0.1:{prop_port}/v1"
        d3["proposer"]["model_sha256"]=sha(fake_model)
        d3["route"]["llama_server_sha256"]=sha(fake_server)
        d3["route"]["server_argv"]=proposer_argv
        d3["route"]["host"]=HOST; d3["route"]["cpu_affinity"]="80-87"
        doc["memory"]={"poll_seconds":0.05,"proposer_gpu_uuid":"GPU-TEST-PROPOSER","sidecar_gpu_uuid":"GPU-TEST-SIDECAR",
                       "proposer_min_free_mib":23608,"sidecar_min_free_mib":11390,
                       "proposer_running_min_free_mib":2048,"sidecar_running_min_free_mib":2048}
        limits=dict(base_pins["limits"]); limits["audit_fits"]=2240; limits["max_attempts"]=2
        doc["limits"]=limits
        doc["admissible_campaign_ids"]=list(start_ids)
        doc["first_pair_campaign_ids"]=list(start_ids)
        return doc
    wj(root/"pins-first-pair.json",make_pins(True))
    wj(root/"pins-full.json",make_pins(False))
    return {"start":start,"base_pins":base_pins,"prop_port":prop_port,"side_port":side_port,
            "observed_path":observed_path,"roster_path":roster_path,"base_dir":base_dir,"root":root,"dep":DEPLOY,"out":OUT}

def run_sequence(fx,label,audit_only=False,plant_old=False):
    global BASE,ROOT,DEPLOY,OUT
    BASE=fx["base_dir"]; ROOT=fx["root"]; DEPLOY=fx["dep"]; OUT=fx["out"]
    OUT.mkdir(parents=True,exist_ok=True)
    env=base_env()
    # first pair with real worker, real manager/client, real runner
    if not audit_only:
        p=run(f"{label}_00_start_services",["bash",str(ROOT/"scripts"/"start_services.sh")],env=env,timeout=180)
        check(f"{label}_services_started",p.returncode==0,{"rc":p.returncode,"tail":(p.stdout+p.stderr)[-400:]})
        p1=run(f"{label}_01_first_pair",["bash",str(ROOT/"scripts"/"start_first_pair.sh"),f"test-job-42-{label}-first"],env=env,timeout=2400)
        br=rj(ROOT/"batch-output"/"batch_result.json") if (ROOT/"batch-output"/"batch_result.json").is_file() else None
        check(f"{label}_first_pair_complete",p1.returncode==0 and br is not None and br.get("status")=="COMPLETE"
              and br.get("campaigns_total")==2 and br.get("campaigns_completed")==2
              and len(br.get("pair_checks",[]))==1 and all(x.get("status")=="pass" for x in br.get("pair_checks",[])),
              {"rc":p1.returncode,"result":{k:br.get(k) for k in ("status","campaigns_total","campaigns_completed","attempts_run")} if br else None,
               "pair_checks":br.get("pair_checks") if br else None,"stderr_tail":p1.stderr[-600:]})
        hits,files=scan_metric_leaks(ROOT,OUT)
        if not plant_old:
            check(f"{label}_first_pair_no_metric_leak",not hits,{"scanned_files":files,"hits":hits[:10]})
        else:
            check(f"{label}_plant_old_detector_finds_leak",bool(hits),{"scanned_files":files,"hits":hits[:10]})
            RESULT["plant_first_pair_hits"]=hits
        # durable final list on root A
        p2=run(f"{label}_02_build_final_list",[PY,"-B",str(ROOT/"scripts"/"durable_copy.py"),"build-final-list","--root",str(ROOT)],env=env,timeout=300)
        info=json.loads(p2.stdout) if p2.stdout.strip() else {}
        p2v=run(f"{label}_02_verify_final_list",[PY,"-B",str(ROOT/"scripts"/"durable_copy.py"),"verify-list","--root",str(ROOT),"--list","durable-copy/records.sha256"],env=env,timeout=300)
        inv=json.loads(p2v.stdout) if p2v.stdout.strip() else {}
        check(f"{label}_complete_digest_list",p2.returncode==0 and info.get("ok") is True
              and p2v.returncode==0 and inv.get("ok") is True and info.get("inventory_count",0)>0,
              {"count":info.get("inventory_count"),"list_sha256":info.get("list_sha256"),
               "records_sha256":sha(ROOT/"durable-copy"/"records.sha256") if (ROOT/"durable-copy"/"records.sha256").is_file() else None})
        # forecast digests
        fd_job=f"test-job-42-{label}-fd"
        fd_cmd=[PY,"-B",str(ROOT/"lease_runner.py"),"--pins",str(ROOT/"pins-full.json"),"--observed",str(ROOT/"observed.json"),
                "--lock-dir",str(ROOT/"r1_locks"),"--record-dir",str(ROOT/"lease-records"),
                "--job-id",fd_job,"--",PY,"-B",str(ROOT/"launch_wrapper.py"),"job","forecast-digests",fd_job,
                "--out",str(ROOT/"forecast-digests.json")]
        pfd=run(f"{label}_03_forecast_digests",fd_cmd,env=env,timeout=600)
        check(f"{label}_forecast_digests",pfd.returncode==0 and (ROOT/"forecast-digests.json").is_file(),{"rc":pfd.returncode,"tail":(pfd.stdout+pfd.stderr)[-400:]})
        # publication fixture
        pub_bare=BASE/"publication.git"; pub_repo=BASE/"publication-repo"
        if not pub_bare.exists():
            subprocess.run(["git","init","--bare","-q",str(pub_bare)],check=True)
            subprocess.run(["git","init","-q",str(pub_repo)],check=True)
            subprocess.run(["git","-C",str(pub_repo),"config","user.email","test@example.com"],check=True)
            subprocess.run(["git","-C",str(pub_repo),"config","user.name","test"],check=True)
        pub_rel="reports/20261217-42-rehearsal/forecast-digests.json"
        dest=pub_repo/pub_rel; dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/"forecast-digests.json",dest)
        subprocess.run(["git","-C",str(pub_repo),"add",pub_rel],check=True)
        subprocess.run(["git","-C",str(pub_repo),"commit","-q","-m","publish forecast digests task42"],check=True)
        subprocess.run(["git","-C",str(pub_repo),"branch","-M","coordinator"],check=True)
        subprocess.run(["git","-C",str(pub_repo),"push","-q",str(pub_bare),"coordinator:refs/heads/coord/coordinator"],check=True)
        PUB_COMMIT=subprocess.check_output(["git","-C",str(pub_repo),"rev-parse","HEAD"],text=True).strip()
        subprocess.run(["git","-C",str(ROOT/"src"),"remote","set-url","origin",str(pub_bare)],check=True)
        subprocess.run(["git","-C",str(ROOT/"src"),"update-ref","-d","refs/remotes/origin/coord/coordinator"],check=False)
        subprocess.run(["git","-C",str(ROOT/"src"),"fetch","-q","origin","refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"],check=True)
        fx["PUB_COMMIT"]=PUB_COMMIT; fx["pub_rel"]=pub_rel
    # audit start with real harness worker
    start=fx["start"]
    attempts=[ROOT/"batch-output"/"attempts"/start["campaign_id"]/a/"attempt-01" for a in start["arm_order"]]
    audit_job=f"test-job-42-{label}-audit"
    p_audit=run(f"{label}_04_audit_real",["bash",str(ROOT/"scripts"/"run_audit.sh"),audit_job,
                "--forecast-digests-commit",f"{fx['PUB_COMMIT']}:{fx['pub_rel']}",
                "--campaign",str(attempts[0]),"--campaign",str(attempts[1])],env=env,timeout=2400)
    ad=fx["root"]/"audit"/audit_job
    adoc=rj(ad/"out"/"audit_records.json") if (ad/"out"/"audit_records.json").is_file() else None
    afits=(adoc or {}).get("audit_fits",{})
    check(f"{label}_audit_real_complete",p_audit.returncode==0 and adoc is not None and adoc.get("status")=="COMPLETE"
          and len(adoc.get("starts",[]))==1 and len(adoc.get("campaigns",[]))==2
          and afits.get("planned")==30 and afits.get("used")==30 and all(c.get("status")=="COMPLETE" for c in adoc.get("campaigns",[])),
          {"rc":p_audit.returncode,"status":(adoc or {}).get("status"),"fits":afits,
           "starts":len((adoc or {}).get("starts",[])),"campaigns":len((adoc or {}).get("campaigns",[])),
           "stderr_tail":(p_audit.stdout+p_audit.stderr)[-500:]})
    hits,files=scan_metric_leaks(ROOT,OUT)
    if not plant_old:
        check(f"{label}_audit_no_metric_leak",not hits,{"scanned_files":files,"hits":hits[:10]})
    else:
        check(f"{label}_plant_old_detector_finds_leak",bool(hits),{"scanned_files":files,"hits":hits[:10]})
        RESULT["plant_audit_hits"]=hits
    if plant_old:
        RESULT["plant_metric_hits"]=RESULT.get("plant_first_pair_hits",[])+RESULT.get("plant_audit_hits",[])
        return
    # summary from root A with its own digest list
    seal=ad/"audit-seal.json"
    seal_rel=f"reports/20261217-42-rehearsal/{label}-audit-seal.json"
    pub_repo=fx["base_dir"]/"publication-repo"
    sdest=pub_repo/seal_rel; sdest.parent.mkdir(parents=True,exist_ok=True)
    if seal.is_file():
        shutil.copy2(seal,sdest)
        subprocess.run(["git","-C",str(pub_repo),"add",seal_rel],check=True)
        subprocess.run(["git","-C",str(pub_repo),"commit","-q","-m",f"publish audit seal {label}"],check=True)
        SEAL_COMMIT=subprocess.check_output(["git","-C",str(pub_repo),"rev-parse","HEAD"],text=True).strip()
        subprocess.run(["git","-C",str(pub_repo),"push","-q",str(fx["base_dir"]/"publication.git"),"coordinator:refs/heads/coord/coordinator"],check=True)
        subprocess.run(["git","-C",str(ROOT/"src"),"fetch","-q","origin","refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"],check=True)
    else:
        SEAL_COMMIT="0"*40
    summary=ROOT/"summary.json"
    p_sum=run(f"{label}_05_summary_rootA",["bash",str(ROOT/"scripts"/"run_blinded_summary.sh"),
               f"test-job-42-{label}-summary","--audit-seal-commit",f"{SEAL_COMMIT}:{seal_rel}",
               "--forecast-digests-commit",f"{fx['PUB_COMMIT']}:{fx['pub_rel']}",
               "--audits",str(ad/"out"/"audit_records.json"),
               "--audit-sums",str(ad/"out"/"SHA256SUMS"),
               "--roster",str(ROOT/"roster.json"),
               "--plan",str(ad/"audit-plan.json"),
               "--plan-sha256",sha(ad/"audit-plan.json"),
               "--constants",str(ROOT/"src"/"docs/r1/reports/d3_g2_20261127/d3_constants.json"),
               "--constants-sha256",fx["base_pins"]["d3"]["constants"]["sha256"],
               "--pins",str(ROOT/"pins-full.json"),"--out",str(summary)],env=env,timeout=600)
    sdoc=rj(summary) if summary.is_file() else None
    check(f"{label}_summary_from_rootA",p_sum.returncode==0 and sdoc is not None
          and sdoc.get("status") in ("DEGENERATE","MISSING"),
          {"rc":p_sum.returncode,"status":(sdoc or {}).get("status"),"keys":sorted(sdoc.keys()) if sdoc else None,
           "stderr_tail":(p_sum.stdout+p_sum.stderr)[-400:]})
    hits,files=scan_metric_leaks(ROOT,OUT)
    check(f"{label}_summary_no_metric_leak",not hits,{"scanned_files":files,"hits":hits[:10]})
    # copy audit directory to B (copyB under base) with equal digests
    def tree_digests(d):
        out={}
        for p in sorted(d.rglob("*")):
            if p.is_file(): out[p.relative_to(d).as_posix()]=sha(p)
        return out
    copy_b=fx["base_dir"]/"copyB"/"audit"/audit_job
    if copy_b.exists(): shutil.rmtree(copy_b)
    shutil.copytree(ad,copy_b)
    da=tree_digests(ad); db=tree_digests(copy_b)
    check(f"{label}_audit_copy_to_B_equal_digests",len(da)>0 and da==db,
          {"files":len(da),"digest_of_digest_map":hashlib.sha256(json.dumps(da,sort_keys=True).encode()).hexdigest()})
    RESULT["audit_dir"]=str(ad); RESULT["audit_dir_digests"]=da
    RESULT["audit_copyB_dir"]=str(copy_b)
    RESULT["audit_records_sha256"]=sha(ad/"out"/"audit_records.json") if (ad/"out"/"audit_records.json").is_file() else None
    RESULT["summary_status"]=(sdoc or {}).get("status")
    # stop services
    try:
        p=run(f"{label}_99_stop_services",["bash",str(ROOT/"scripts"/"stop_services.sh")],env=env,timeout=120)
        RESULT["stop_services_rc"]=p.returncode
    except Exception as exc: RESULT["stop_services_error"]=str(exc)
    for name in ("fake_server","stub_sidecar_42.py"):
        subprocess.run(["pkill","-f",str(fx["base_dir"]/name)],capture_output=True)

def main():
    # production root untouched before
    prod_bad=[n for n in ("batch-output","audit","start-checks","lease-records","service-records","service-logs","r1_locks","forecast-digests.json","summary.json","publication-list.json") if (PROD_ROOT/n).exists()]
    check("production_root_untouched_before",not prod_bad,prod_bad)
    expected_code=build_root(ROOT,NEW_A4,BASE)
    expected_pins_code=json.loads((REAL_ROOT/"pins-full.json").read_text()).get("code_commit")
    expected_env=os.environ.get("A4_EXPECTED_CODE")
    check("candidate_a4_job_new",sha(ROOT/"a4_job.py")==sha(NEW_A4),sha(ROOT/"a4_job.py"))
    check("candidate_four_files_new",
          sha(ROOT/"a4_job.py")==sha(BUNDLE/"stage30"/"a4_job.py")
          and all(sha(ROOT/"scripts"/n)==sha(BUNDLE/"stage30"/"scripts"/n)
                  for n in ("allocation_common.py","allocation_backstop.py","pair_hours_watchdog.py")),
          {"a4_job":sha(ROOT/"a4_job.py"),
           "allocation_common":sha(ROOT/"scripts"/"allocation_common.py"),
           "allocation_backstop":sha(ROOT/"scripts"/"allocation_backstop.py"),
           "pair_hours_watchdog":sha(ROOT/"scripts"/"pair_hours_watchdog.py")})
    check("src_head_new_code",len(expected_code)==40 and expected_code==expected_pins_code
          and (expected_env is None or expected_code==expected_env),
          {"head":expected_code,"pins_code":expected_pins_code,"expected_env":expected_env})
    fx=setup_fixture(BASE,ROOT,expected_code)
    RESULT["code_commit"]=expected_code
    run_sequence(fx,"new")
    # plant with former a4_job.py on a copy of the completed root (campaign records already sealed)
    plant_base=BASE/"plant-old"; plant_root=plant_base/"root"
    plant_base.mkdir(parents=True,exist_ok=True)
    log(f"copy completed new root to plant root {plant_root}")
    if plant_root.exists(): shutil.rmtree(plant_root)
    subprocess.run(["cp","-a",str(ROOT),str(plant_root)],check=True)
    # replace a4_job with former file and re-patch its absolute paths? a4_job is root-relative; wrapper allowlist in copied launch_wrapper points to old ROOT path -> re-patch to plant_root
    shutil.copy2(OLD_A4,plant_root/"a4_job.py"); (plant_root/"a4_job.py").chmod(0o755)
    check("plant_a4_job_former",sha(plant_root/"a4_job.py")=="4f4cb83bcd387202ba7364da77ee6108a8675b1f44aabb9251e8c368acd69efa",sha(plant_root/"a4_job.py"))
    # patch copied wrapper allowlist and pins paths for plant root
    wt=(plant_root/"launch_wrapper.py").read_text()
    import re as _re
    wt2=_re.sub(r'ALLOWED_DURABLE_ROOTS = \("[^"]+"(?:, "[^"]+")*,?\)', f'ALLOWED_DURABLE_ROOTS = ("{plant_root}",)', wt)
    (plant_root/"launch_wrapper.py").write_text(wt2); (plant_root/"launch_wrapper.py").chmod(0o755)
    # rewrite copied pins paths from ROOT to plant_root for pins/full/first and update wrapper sha
    for pf in (plant_root/"pins-full.json",plant_root/"pins-first-pair.json"):
        doc=rj(pf)
        doc["repo_root"]=str(plant_root/"src"); doc["observed_path"]=str(plant_root/"observed.json")
        doc["durable_root"]=str(plant_root); doc["batch_output_root"]=str(plant_root/"batch-output")
        doc["lease_lock_dir"]=str(plant_root/"r1_locks"); doc["lease_record_dir"]=str(plant_root/"lease-records")
        doc["launch_wrapper"]={"path":str(plant_root/"launch_wrapper.py"),"sha256":sha(plant_root/"launch_wrapper.py")}
        doc["clientdeps"]={"path":str(plant_root/"clientdeps"),"list_path":str(plant_root/"clientdeps.sha256"),
                           "sha256":sha(plant_root/"clientdeps.sha256"),"file_count":sum(1 for p in (plant_root/"clientdeps").rglob("*") if p.is_file())}
        doc["a4_pins"]["x_model"]={"path":str(plant_root/"x_model.json"),"sha256":sha(plant_root/"x_model.json")}
        for k,v in doc["bindings"].items():
            fname=Path(v["path"]).name; v["path"]=str(plant_root/fname); v["sha256"]=sha(plant_root/fname)
        doc["audit_data_caches"]["root"]=str(plant_root/"data_cache_20261127T134927Z")
        doc["d3"]["data_cache_root"]=str(plant_root/"data_cache_20261127T134927Z")
        wj(pf,doc)
    # publication repo path in copied src already points to new BASE/publication.git; commit exists; audit uses same
    plant_fx={"start":fx["start"],"base_pins":fx["base_pins"],"base_dir":plant_base,"root":plant_root,
              "dep":plant_base/"deploy","out":plant_base/"out","PUB_COMMIT":fx["PUB_COMMIT"],"pub_rel":fx["pub_rel"]}
    # need deploy files in plant base
    dep=plant_base/"deploy"; dep.mkdir(parents=True,exist_ok=True)
    for f in ("stub_sidecar_42.py","nvidia_smi.py","loopback_proposer_42.py"):
        shutil.copy2(BUNDLE/"deploy26"/f,dep/f)
    fakebin=plant_base/"fakebin"; fakebin.mkdir(exist_ok=True)
    shutil.copy2(dep/"nvidia_smi.py",fakebin/"nvidia-smi"); (fakebin/"nvidia-smi").chmod(0o755)
    # run audit only with old a4_job (campaign records already completed); services not needed for audit
    run_sequence(plant_fx,"old",audit_only=True,plant_old=True)
    prod_bad=[n for n in ("batch-output","audit","start-checks","lease-records","service-records","service-logs","r1_locks","forecast-digests.json","summary.json","publication-list.json") if (PROD_ROOT/n).exists()]
    check("production_root_untouched_after",not prod_bad,prod_bad)
    # Task -48 addendum 6 pre-refresh: the real root A stays at the accepted
    # fd9471318 (v8 files) until the candidate staging rehearsal and this
    # real-worker case pass; this case must not require or cause the refresh.
    old_v8 = {
        "a4_job.py": "caf3b225ddfe3e5e92defa5f21cb7f548dcf5291a2970e084c233c4995d660c0",
        "lease_runner.py": "e0d2d82fb537584fc1d78bd1dca65afcbd4e89591b94935bfb4c083eeb6a4596",
        "scripts/allocation_common.py": "f8ae208679e50c0b20a92b2e58cfff4eb92ac4419447b1a7a1855488d94a932c",
        "scripts/allocation_scope.py": "abbe5a76b8f39e0f0d0e8b4ff782bb19eb61370082c7eeddfd5c6f820b5b8f78",
        "scripts/start_services.sh": "f8f190c168fb2a30620bc8272e1b781b3f0ae7945a7947869259926b12a4bc41",
        "scripts/start_first_pair.sh": "f72511a45dc055367ee95c91a65c8726d837782a7acdb516cc758547f3f55b51",
        "scripts/start_continuation.sh": "12f30e736b08211756f3a0e487ca8cad5f08fb3f426b69454dc944b60ecc78e3",
        "scripts/resume_after_stop.sh": "0dfb634b6e5fb2cfc205c86375af881f24755dddf34fac0dcff2d4aa1fae2d69",
        "scripts/stop_services.sh": "2c16cde71d29e7d61b97f33bca3eca9cefd37e28fc368bf8464cfd6902ce712c",
        "scripts/allocation_backstop.py": "ac36b7a4ed67fda2544a0185eae90e212c6734e447d73fad7bcbe06755236872",
        "scripts/pair_hours_watchdog.py": "f04ae85caf7398b29448134c213513c9e65e82d5a64e6e998d41fc45e83294b1",
    }
    old_ok = {k: sha(PROD_ROOT/k) == v for k, v in old_v8.items()}
    old_code = subprocess.check_output(["git","-C",str(PROD_ROOT/"src"),"rev-parse","HEAD"],text=True).strip()
    check("production_root_still_v8_pins",
          all(old_ok.values()) and old_code == "fd94713181fc3f564bd269bd7fd29ee731fe45cd"
          and (PROD_ROOT/"scripts"/"allocation_scope.py").exists(),
          {"files": old_ok, "code": old_code,
           "allocation_scope_present": (PROD_ROOT/"scripts"/"allocation_scope.py").exists()})
    RESULT["replaced_parts"]={"worker":"real LocalWorker (first pair) and real harness_runner (audit start); no worker shim",
        "manager_client":"real A._manager + real langchain_openai client",
        "proposer":"compiled fake_server_42 stand-in ELF server (not Gemma llama-server); pinned server-identity check passes",
        "sidecar":"stub_sidecar_42.py production Sidecar with fake loader (not A5 model)",
        "nvidia_smi":"fake L40S reporting script",
        "launch_wrapper":"test root allowlist patched to test roots; production wrapper unchanged",
        "audit_and_summary":"real production scripts/audit runner/audit plan/summary; audit and summary run from test root A on deepthought2 with its complete durable digest list; audit dir copied to copyB with equal digests"}
    return 0
if __name__=="__main__":
    try: rc=main()
    except Exception as exc:
        RESULT["failures"].append("exception"); RESULT["exception"]=f"{type(exc).__name__}: {exc}"
        import traceback; traceback.print_exc()
        try: subprocess.run(["bash",str(ROOT/"scripts"/"stop_services.sh")],capture_output=True,timeout=60)
        except Exception: pass
        rc=1
    finally:
        RESULT["finished_utc"]=utc(); RESULT["ok"]=not RESULT["failures"]
        wj(RESULT_BASE/"result.json",RESULT)
        log(f"RESULT ok={RESULT['ok']} failures={RESULT['failures']}")
    raise SystemExit(0 if RESULT.get("ok") else 1)
