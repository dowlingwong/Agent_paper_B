#!/home/dwong/anaconda3/bin/python3
"""Task 42 rehearsal cases A/B: real manager+client rejected/unparseable first proposal F/X pairs,
controller stop in one arm, and audit plan holding the stopped campaign. Test seeds only."""
from __future__ import annotations
import copy, hashlib, json, os, shutil, socket, subprocess, sys, time
from pathlib import Path

REAL_ROOT = Path(os.environ.get("A4_TEST_REAL_ROOT", "/var/tmp/pbc-20261217-42-staging"))
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PY = "/home/dwong/anaconda3/bin/python3"
BUNDLE = Path(__file__).resolve().parent
BASE = Path(sys.argv[1]).resolve()
ROOT = BASE / "root"
DEPLOY = BASE / "deploy"
STAGE = BASE / "stage"
OUT = BASE / "out"
BASE.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
HOST = socket.gethostname().split(".")[0]

def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def log(m): print(f"[{utc()}] {m}", flush=True)
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20), b''): h.update(b)
    return h.hexdigest()
def rj(p): return json.loads(Path(p).read_text())
def wj(p,o):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(o,indent=1,sort_keys=True,allow_nan=False)+"\n")
RESULT={"task":"compute/20261217-42","mode":"rehearsal_ab_real_manager_controller_stop","host":HOST,"base":str(BASE),"started_utc":utc(),"checks":{},"failures":[]}
def check(name,cond,detail=None):
    RESULT["checks"][name]={"ok":bool(cond),"detail":detail}
    if not cond: RESULT["failures"].append(name)
    log(("CHECK PASS " if cond else "CHECK FAIL ")+name+("" if cond else f": {detail}"))
    return bool(cond)

def base_env(extra=None):
    env=os.environ.copy()
    env.update({"PATH":str(BASE/"fakebin")+":"+env.get("PATH",""),
                "PYTHONPATH":str(DEPLOY/"shim"),
                "AR_HARNESS_ROOT":str(HARNESS),"PYTHONDONTWRITEBYTECODE":"1",
                "A4_TEST_ROOT":str(ROOT),"A4_TEST_HARNESS":str(HARNESS)})
    if extra: env.update(extra)
    return env
def run(name,cmd,env=None,timeout=1200):
    log(f"RUN {name}: {cmd}")
    p=subprocess.run(cmd,env=env or base_env(),capture_output=True,text=True,timeout=timeout)
    (OUT/f"{name}.out").write_text(p.stdout); (OUT/f"{name}.err").write_text(p.stderr)
    wj(OUT/f"{name}.rc.json",{"cmd":cmd,"rc":p.returncode})
    return p

def main():
    if ROOT.exists(): raise SystemExit(f"refusing existing root {ROOT}")
    log(f"copy {REAL_ROOT} -> {ROOT}")
    subprocess.run(["cp","-a",str(REAL_ROOT),str(ROOT)],check=True)
    EXPECTED_CODE=subprocess.check_output(["git","-C",str(REAL_ROOT/"src"),"rev-parse","HEAD"],text=True).strip()
    RESULT["code_commit"]=EXPECTED_CODE
    # stage scripts and deploy files
    DEPLOY.mkdir(parents=True,exist_ok=True); (DEPLOY/"shim").mkdir(parents=True,exist_ok=True)
    for f in ("a4_job.py","lease_runner.py","a4_start_check.py","launch_wrapper.py","pins-full.json","pins-first-pair.json","clientdeps.sha256"):
        if (BUNDLE/"stage30"/f).is_file():
            shutil.copy2(BUNDLE/"stage30"/f, ROOT/f)
    for sname in ("allocation_common.py","allocation_backstop.py","pair_hours_watchdog.py"):
        src_s=BUNDLE/"stage30"/"scripts"/sname
        if src_s.is_file():
            shutil.copy2(src_s, ROOT/"scripts"/sname)
            (ROOT/"scripts"/sname).chmod(0o755)
    for f in ("stub_sidecar_42.py","nvidia_smi.py"):
        shutil.copy2(BUNDLE/"deploy26"/f, DEPLOY/f)
    shutil.copy2(BUNDLE/"deploy26"/"loopback_proposer_42.py", DEPLOY/"loopback_proposer_42.py")
    shutil.copy2(BUNDLE/"deploy26"/"sitecustomize_42_ab.py", DEPLOY/"shim"/"sitecustomize.py")
    for f in ("a4_job.py","a4_start_check.py","lease_runner.py","launch_wrapper.py"): (ROOT/f).chmod(0o755)
    for p in sorted((ROOT/"scripts").glob("*")):
        if p.is_file(): p.chmod(0o755)
    # scripts replace old root strings if present
    for script in sorted((ROOT/"scripts").glob("*.sh")):
        txt=script.read_text()
        for old in (str(REAL_ROOT), "/work/dwong/pbc-20261216-19-a4"):
            if old in txt: txt=txt.replace(old,str(ROOT))
        script.write_text(txt); script.chmod(0o755)
    # patch wrapper allowlist in test root only
    ALLOWED_PROD='ALLOWED_DURABLE_ROOTS = ("/var/tmp/pbc-20261217-39-a4", "/work/dwong/pbc-20261217-39-a4/campaign-copy")'
    wt=(ROOT/"launch_wrapper.py").read_text()
    check("wrapper_allowlist_present", wt.count(ALLOWED_PROD)==1, wt.count(ALLOWED_PROD))
    (ROOT/"launch_wrapper.py").write_text(wt.replace(ALLOWED_PROD, f'ALLOWED_DURABLE_ROOTS = ("{ROOT}",)'))
    (ROOT/"launch_wrapper.py").chmod(0o755)
    # fake nvidia-smi and model
    fakebin=BASE/"fakebin"; fakebin.mkdir(exist_ok=True)
    shutil.copy2(DEPLOY/"nvidia_smi.py", fakebin/"nvidia-smi"); (fakebin/"nvidia-smi").chmod(0o755)
    fake_model=BASE/"fake_model.gguf"; fake_model.write_bytes(b"test model bytes task42 ab\n")
    fake_server=BASE/"fake_server"
    subprocess.run(["gcc","-O2","-o",str(fake_server),str(BUNDLE/"deploy26"/"fake_server_42.c")],check=True)
    fake_server.chmod(0o755)
    # ports and sidecar pin
    sys.path.insert(0,str(HARNESS/"src")); sys.path.insert(0,str(ROOT/"src")); sys.path.insert(0,str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"]=str(HARNESS); os.environ["PYTHONDONTWRITEBYTECODE"]="1"
    from r1.c3 import a4_pilot_batch as PB
    from r1.c3 import a4_seed_roster as RS
    from r1.c3 import live_ablation as LA
    from r1.c3.serve import Pin, write_fake_pin
    def free_port():
        s=socket.socket(); s.bind(("127.0.0.1",0)); p=s.getsockname()[1]; s.close(); return p
    prop_port=free_port(); side_port=free_port()
    while side_port==prop_port: side_port=free_port()
    prop_health=f"http://127.0.0.1:{prop_port}/health"
    sidecar_health=f"http://127.0.0.1:{side_port}/health"
    fake_sidecar_pin=write_fake_pin(BASE/"sidecar-pin")
    sc={"url":f"http://127.0.0.1:{side_port}","digest":Pin.load(fake_sidecar_pin).digest}
    # roster and starts
    roster=RS.build_roster(start_base=13_000_001,audit_base=13_200_001,confirmation_block=(13_100_001,13_100_427),seed=20261222)
    RS.check_roster(roster)
    roster_path=ROOT/"roster.json"; wj(roster_path,roster)
    start_reject=next(s for s in roster["starts"] if s["task"]=="digits_mlp")
    start_parse=next(s for s in roster["starts"] if s["task"]=="openml_breast_w")
    start_stop=[s for s in roster["starts"] if s["task"]=="digits_mlp"][1]
    log(f"starts reject={start_reject['campaign_id']} parse={start_parse['campaign_id']} stop={start_stop['campaign_id']}")
    # x_model payload for both tasks
    features=list(LA.X_BASE_FEATURES)+list(LA.X_MISSING_INDICATORS)+["mode_is_second"]
    base_features=list(LA.X_BASE_FEATURES)
    y=[1.0/12.0]*12
    task_payload={n:{"means":[0.0]*len(base_features),"sds":[1.0]*len(base_features),"ids":["r1"],
                     "X":[[0.0]*len(features)],"Y":[y],"T":y} for n in ("digits_mlp","openml_breast_w")}
    x_payload={"schema":LA.X_MODEL_SCHEMA,"mode":"reduced","reason":"task42 rehearsal fixture",
               "features":features,"base_features":base_features,"modes":["append_only_summary","none"],
               "second_mode":"none","k_neighbors":20,"shrinkage":10,"tasks":task_payload}
    x_model=ROOT/"x_model.json"; x_model.write_bytes(json.dumps(x_payload,sort_keys=True,separators=(",",":")).encode()+b"\n")
    observed={"model":"NVIDIA L40S","proposer_model":"gemma4_31b","memory_check":"pass","lease":False,
              "gpu_uuid":"GPU-TEST-PROPOSER","driver":"570.211.01","memory_total":46068,"memory_free":31000,
              "other_processes_start":0,"other_processes_end":0,"request":"task42 rehearsal","scope":"tier-2 temp test",
              "environment_freeze":"fake","host_class":HOST,"hostname":HOST,"real_host":HOST,
              "lease_path":str(ROOT/"r1_locks"/"GPU-TEST-PROPOSER.lock"),"chunk_start_utc":"2026-12-16T00:00:00Z"}
    observed_path=ROOT/"observed.json"; wj(observed_path,observed)
    base_pins=rj(REAL_ROOT/"pins-full.json")
    log_path=BASE/"proposer_requests.log"
    proposer_argv=[str(fake_server),"-m",str(fake_model),"--host","127.0.0.1","--port",str(prop_port),
                   "--alias","gemma4_31b","--log",str(log_path),
                   "--reject-node",start_reject["task"],"--unparse-node",start_parse["task"]]
    def make_pins(admissible, first_pair_ids, runtime_override=None):
        doc=copy.deepcopy(base_pins)
        doc["code_commit"]=EXPECTED_CODE
        doc["repo_root"]=str(ROOT/"src"); doc["harness_root"]=str(HARNESS)
        doc["observed_path"]=str(observed_path); doc["durable_root"]=str(ROOT)
        doc["batch_output_root"]=str(ROOT/"batch-output")
        doc.pop("durable_root_storage",None); doc.pop("storage",None)
        doc["launch_wrapper"]={"path":str(ROOT/"launch_wrapper.py"),"sha256":sha(ROOT/"launch_wrapper.py")}
        doc["lease_runner"]={"path":str(ROOT/"lease_runner.py"),"sha256":sha(ROOT/"lease_runner.py")}
        cd_inv=sorted(p.relative_to(ROOT).as_posix() for p in (ROOT/"clientdeps").rglob("*") if p.is_file())
        doc["clientdeps"]={"path":str(ROOT/"clientdeps"),"list_path":str(ROOT/"clientdeps.sha256"),
                           "sha256":sha(ROOT/"clientdeps.sha256"),"file_count":len(cd_inv)}
        # keep audit env pins from base (they point to real worker python/venv) but data cache root/test paths
        doc["audit_data_caches"]["root"]=str(ROOT/"data_cache_20261127T134927Z")
        doc["d3"]["data_cache_root"]=str(ROOT/"data_cache_20261127T134927Z")
        doc["lease_lock_dir"]=str(ROOT/"r1_locks"); doc["lease_record_dir"]=str(ROOT/"lease-records")
        doc["a4_pins"]={"sidecar":{"url":sc["url"],"expected_digest":sc["digest"]},
                        "x_model":{"path":str(x_model),"sha256":sha(x_model)}}
        doc["bindings"]={"x_model":{"path":str(x_model),"sha256":sha(x_model)},
                         "donor_counts":{"path":str(ROOT/"donor_counts_by_cell_and_fold.json"),"sha256":sha(ROOT/"donor_counts_by_cell_and_fold.json")},
                         "folds":{"path":str(ROOT/"folds.json"),"sha256":sha(ROOT/"folds.json")},
                         "seed_registry":{"path":str(roster_path),"sha256":sha(roster_path)}}
        doc["runtime"]={"proposer_model_path":str(fake_model),"proposer_server_path":str(fake_server),
                        "proposer_health_url":prop_health,"sidecar_health_url":sidecar_health,
                        "proposer_service_argv":proposer_argv,
                        "sidecar_service_argv":[PY,"-B",str(DEPLOY/"stub_sidecar_42.py"),str(BASE),str(side_port),str(ROOT/"src")]}
        d3=doc["d3"]
        d3["proposer"]["base_url"]=f"http://127.0.0.1:{prop_port}/v1"
        d3["proposer"]["model_sha256"]=sha(fake_model)
        d3["route"]["llama_server_sha256"]=sha(fake_server)
        d3["route"]["server_argv"]=proposer_argv
        d3["route"]["host"]=HOST
        d3["route"]["cpu_affinity"]="80-87"
        doc["memory"]={"poll_seconds":0.05,"proposer_gpu_uuid":"GPU-TEST-PROPOSER","sidecar_gpu_uuid":"GPU-TEST-SIDECAR",
                       "proposer_min_free_mib":23608,"sidecar_min_free_mib":11390,
                       "proposer_running_min_free_mib":2048,"sidecar_running_min_free_mib":2048}
        limits=dict(base_pins["limits"]); limits["audit_fits"]=2240; limits["max_attempts"]=2
        doc["limits"]=limits
        doc["admissible_campaign_ids"]=list(admissible)
        doc["first_pair_campaign_ids"]=list(first_pair_ids)
        return doc
    ids_reject=[f"{start_reject['campaign_id']}:{a}" for a in start_reject["arm_order"]]
    ids_parse=[f"{start_parse['campaign_id']}:{a}" for a in start_parse["arm_order"]]
    ids_stop=[f"{start_stop['campaign_id']}:{a}" for a in start_stop["arm_order"]]
    full_ids=[f"{s['campaign_id']}:{a}" for s in roster["starts"] for a in s["arm_order"]]
    # baseline pins for start_services and helper loads
    wj(ROOT/"pins-full.json", make_pins(full_ids, ids_reject))
    wj(ROOT/"pins-first-pair.json", make_pins(ids_reject, ids_reject))
    pins_b1=ROOT/"pins-batch-reject-parse.json"; wj(pins_b1, make_pins(ids_reject+ids_parse, ids_reject))
    pins_b2=ROOT/"pins-batch-stop.json"; wj(pins_b2, make_pins(ids_stop, ids_stop))
    # start services
    p=run("00_start_services",["bash",str(ROOT/"scripts"/"start_services.sh")],timeout=180)
    check("services_started",p.returncode==0,{"rc":p.returncode,"tail":(p.stdout+p.stderr)[-400:]})
    def batch(name,pins_path,out_dir,extra_env=None,timeout=1200):
        cmd=[PY,"-B",str(ROOT/"lease_runner.py"),"--pins",str(pins_path),"--observed",str(ROOT/"observed.json"),
             "--lock-dir",str(ROOT/"r1_locks"),"--record-dir",str(ROOT/"lease-records"),
             "--job-id",name,"--",PY,"-B",str(ROOT/"launch_wrapper.py"),"batch",
             "--roster",str(roster_path),"--pins",str(pins_path),"--out",str(out_dir),"--job-id",name]
        return run(name,cmd,env=base_env(extra_env),timeout=timeout)
    # batch 1: reject + unparse F/X pairs with real manager/client
    out1=BASE/"out-reject-parse"
    p1=batch("test-job-42-ab-reject-parse",pins_b1,out1)
    r1=rj(out1/"batch_result.json") if (out1/"batch_result.json").is_file() else None
    check("reject_parse_batch_complete",p1.returncode==0 and r1 is not None and r1.get("status")=="COMPLETE"
          and r1.get("campaigns_total")==4 and r1.get("campaigns_completed")==4
          and len(r1.get("pair_checks",[]))==2 and all(x.get("status")=="pass" for x in r1.get("pair_checks",[])),
          {"rc":p1.returncode,"result":{k:r1.get(k) for k in ("status","campaigns_total","campaigns_completed","attempts_run")} if r1 else None,
           "pair_checks":r1.get("pair_checks") if r1 else None,"stderr_tail":p1.stderr[-500:]})
    terms={}
    if out1.is_dir():
        for cid in (start_reject["campaign_id"],start_parse["campaign_id"]):
            for arm in ("F","X"):
                tp=out1/"attempts"/cid/arm/"attempt-01"/"terminal.json"
                terms[f"{cid}:{arm}"]=rj(tp).get("status") if tp.is_file() else None
    check("reject_parse_all_terminals_complete",all(v=="COMPLETE" for v in terms.values()) and len(terms)==4,terms)
    http_log=[json.loads(l) for l in log_path.read_text().splitlines() if l.strip()] if log_path.is_file() else []
    modes={}
    for row in http_log: modes[row.get("mode")]=modes.get(row.get("mode"),0)+1
    check("reject_unparse_responses_injected",modes.get("reject_old_wrong",0)>=2 and modes.get("unparseable",0)>=2,modes)
    # verify first ledger row of both arms for each start reflects rejected/parse failure, not lost outcome
    first_rows={}
    for cid,label in ((start_reject["campaign_id"],"reject"),(start_parse["campaign_id"],"parse")):
        for arm in ("F","X"):
            lp=out1/"attempts"/cid/arm/"attempt-01"/"chunk"/"campaigns"/cid/"ledger.jsonl"
            rows=[json.loads(l) for l in lp.read_text().splitlines() if l.strip()] if lp.is_file() else []
            first=rows[0] if rows else {}
            first_rows[f"{label}:{arm}"]={"rows":len(rows),"decision":first.get("decision"),
                                          "failure_category":first.get("failure_category"),
                                          "parse_failed":((first.get("extra") or {}).get("parse_failed")
                                                          if isinstance(first.get("extra"),dict) else None)}
    ok_first=all(v["rows"]>=20 for v in first_rows.values()) and len(first_rows)==4
    check("reject_parse_both_campaigns_reach_end",ok_first,first_rows)
    reject_rows=[v for k,v in first_rows.items() if k.startswith("reject:")]
    parse_rows=[v for k,v in first_rows.items() if k.startswith("parse:")]
    check("reject_first_trial_recorded",len(reject_rows)==2 and all(v.get("failure_category") or v.get("decision") not in (None,"kept") for v in reject_rows),reject_rows)
    check("parse_first_trial_recorded",len(parse_rows)==2 and all(v.get("parse_failed") is True or v.get("failure_category") for v in parse_rows),parse_rows)
    # batch 2: controller stop in one arm
    out2=BASE/"out-controller-stop"
    p2=batch("test-job-42-ab-controller-stop",pins_b2,out2,extra_env={"A4_TEST_CONTROLLER_STOP":"1"})
    r2=rj(out2/"batch_result.json") if (out2/"batch_result.json").is_file() else None
    check("controller_stop_batch_complete",p2.returncode==0 and r2 is not None and r2.get("status")=="COMPLETE"
          and r2.get("campaigns_total")==2 and r2.get("campaigns_completed")==2
          and len(r2.get("pair_checks",[]))==1 and all(x.get("status")=="pass" for x in r2.get("pair_checks",[])),
          {"rc":p2.returncode,"result":{k:r2.get(k) for k in ("status","campaigns_total","campaigns_completed")} if r2 else None,
           "pair_checks":r2.get("pair_checks") if r2 else None,"stderr_tail":p2.stderr[-500:]})
    stop_terms={}; stop_snaps={}; attempts_stop=[]
    cid_stop=start_stop["campaign_id"]
    for arm in start_stop["arm_order"]:
        adir=out2/"attempts"/cid_stop/arm/"attempt-01"
        attempts_stop.append(adir)
        tp=adir/"terminal.json"; spl=adir/"chunk"/"campaigns"/cid_stop/"snapshots"/"final.json"
        stop_terms[arm]=rj(tp).get("status") if tp.is_file() else None
        if spl.is_file():
            sp=rj(spl); stop_snaps[arm]={"ended_on":sp.get("ended_on"),"w":sp.get("w")}
    check("controller_stop_terminals_complete",all(v=="COMPLETE" for v in stop_terms.values()) and len(stop_terms)==2,stop_terms)
    check("controller_stop_in_one_arm",sum(1 for v in stop_snaps.values() if v.get("ended_on")=="stop")==1
          and all(v.get("w") is not None for v in stop_snaps.values()),stop_snaps)
    # the controller-stopped pair carries a stored passing pair check
    pair_stop_path=out2/"pair-checks"/f"{cid_stop}.json"
    pair_stop_doc=rj(pair_stop_path) if pair_stop_path.is_file() else {}
    check("controller_stop_pair_check_pass",
          pair_stop_doc.get("status")=="pass"
          and pair_stop_doc.get("campaign_id")==cid_stop
          and set(str(a) for a in (pair_stop_doc.get("arms") or []))==set(start_stop["arm_order"]),
          {"path":str(pair_stop_path),"status":pair_stop_doc.get("status"),
           "arms":pair_stop_doc.get("arms"),"campaign_id":pair_stop_doc.get("campaign_id")})
    # Addendum 4: a second controller-stopped pair on a fresh start (one arm stopped, one kept)
    start_stop2=[s for s in roster["starts"] if s["task"]=="digits_mlp"][2]
    cid_stop2=start_stop2["campaign_id"]
    ids_stop2=[f"{cid_stop2}:{a}" for a in start_stop2["arm_order"]]
    pins_b3=ROOT/"pins-batch-stop2.json"; wj(pins_b3, make_pins(ids_stop2, ids_stop2))
    out3=BASE/"out-controller-stop-2"
    p3=batch("test-job-42-ab-controller-stop-2",pins_b3,out3,extra_env={"A4_TEST_CONTROLLER_STOP":"1"})
    r3=rj(out3/"batch_result.json") if (out3/"batch_result.json").is_file() else None
    check("controller_stop_second_pair_complete",p3.returncode==0 and r3 is not None and r3.get("status")=="COMPLETE"
          and r3.get("campaigns_total")==2 and r3.get("campaigns_completed")==2
          and len(r3.get("pair_checks",[]))==1 and all(x.get("status")=="pass" for x in r3.get("pair_checks",[])),
          {"rc":p3.returncode,"result":{k:r3.get(k) for k in ("status","campaigns_total","campaigns_completed")} if r3 else None,
           "pair_checks":r3.get("pair_checks") if r3 else None,"stderr_tail":p3.stderr[-500:]})
    stop2_terms={}; stop2_snaps={}; attempts_stop2=[]
    for arm in start_stop2["arm_order"]:
        adir=out3/"attempts"/cid_stop2/arm/"attempt-01"
        attempts_stop2.append(adir)
        tp=adir/"terminal.json"; spl=adir/"chunk"/"campaigns"/cid_stop2/"snapshots"/"final.json"
        stop2_terms[arm]=rj(tp).get("status") if tp.is_file() else None
        if spl.is_file():
            sp=rj(spl); stop2_snaps[arm]={"ended_on":sp.get("ended_on"),"w":sp.get("w")}
    check("controller_stop_second_pair_terminals_and_one_arm",
          all(v=="COMPLETE" for v in stop2_terms.values()) and len(stop2_terms)==2
          and sum(1 for v in stop2_snaps.values() if v.get("ended_on")=="stop")==1
          and all(v.get("w") is not None for v in stop2_snaps.values()),
          {"terminals":stop2_terms,"snapshots":stop2_snaps})
    pair_stop2_path=out3/"pair-checks"/f"{cid_stop2}.json"
    pair_stop2_doc=rj(pair_stop2_path) if pair_stop2_path.is_file() else {}
    check("controller_stop_second_pair_check_pass",
          pair_stop2_doc.get("status")=="pass"
          and pair_stop2_doc.get("campaign_id")==cid_stop2
          and set(str(a) for a in (pair_stop2_doc.get("arms") or []))==set(start_stop2["arm_order"]),
          {"path":str(pair_stop2_path),"status":pair_stop2_doc.get("status"),
           "arms":pair_stop2_doc.get("arms"),"campaign_id":pair_stop2_doc.get("campaign_id")})
    RESULT["stop2_snapshots"]=stop2_snaps
    RESULT["stop2_campaign_id"]=cid_stop2
    # audit plan holds the stopped campaign
    from r1.c3 import a4_audit_plan as AP
    plan=None; plan_err=None
    try:
        plan=AP.build_pilot_audit_plan(attempts_stop)
    except Exception as exc:
        plan_err=f"{type(exc).__name__}: {exc}"
    plan_rows=[{"campaign_id":c.get("campaign_id"),"arm":c.get("arm"),
                "final_ended_on":(c.get("configs") or [{}])[-1].get("ended_on")}
               for c in (plan or {}).get("campaigns",[])]
    check("audit_plan_holds_stopped_campaign",plan is not None and plan.get("campaign_count")==2
          and {r["campaign_id"] for r in plan_rows}=={cid_stop}
          and any(r["final_ended_on"]=="stop" for r in plan_rows),
          {"error":plan_err,"campaign_count":(plan or {}).get("campaign_count"),"rows":plan_rows})
    # usage records: real manager/client for all these campaigns
    usage_file=ROOT/"shim_usage.jsonl"
    usage=[json.loads(l) for l in usage_file.read_text().splitlines() if l.strip()] if usage_file.is_file() else []
    real=[r for r in usage if r.get("kind")=="campaign" and r.get("manager")=="real_langgraph_manager_client"]
    check("real_manager_client_used_for_cases",len(real)>=6
          and all(r.get("client")=="real_langchain_openai_client" for r in real),{"real_campaigns":len(real),"rows":real})
    RESULT["http"]={"posts":len(http_log),"modes":modes}
    RESULT["first_rows"]=first_rows
    RESULT["stop_snapshots"]=stop_snaps
    RESULT["audit_plan_rows"]=plan_rows
    RESULT["replaced_parts"]={"worker":"scripted SeededConfigMetricWorker/OpenMLConfigMetricWorker (not LocalWorker)",
        "proposer":"compiled fake_server_42 stand-in ELF server (not Gemma llama-server); pinned server-identity check passes",
        "sidecar":"stub_sidecar_42.py production Sidecar with fake loader (not A5 model)",
        "nvidia_smi":"fake L40S reporting script","controller":"sitecustomize test shim injects one legal E0 stop decision at trial 3 in the controller-stop batch; runner/controller/pair check/audit plan are real",
        "manager_client":"real A._manager + real langchain_openai client","runner_pair_check_audit_plan":"real production code"}
    try:
        p=run("99_stop_services",["bash",str(ROOT/"scripts"/"stop_services.sh")],timeout=120)
        RESULT["stop_services_rc"]=p.returncode
    except Exception as exc:
        RESULT["stop_services_error"]=str(exc)
    for name in ("fake_server","stub_sidecar_42.py"):
        subprocess.run(["pkill","-f",str(BASE/name)],capture_output=True)
    return 0
if __name__=="__main__":
    try:
        rc=main()
    except Exception as exc:
        RESULT["failures"].append("exception")
        RESULT["exception"]=f"{type(exc).__name__}: {exc}"
        import traceback; traceback.print_exc()
        try: subprocess.run(["bash",str(ROOT/"scripts"/"stop_services.sh")],capture_output=True,timeout=60)
        except Exception: pass
        rc=1
    finally:
        RESULT["finished_utc"]=utc()
        RESULT["ok"]=not RESULT["failures"]
        wj(OUT.parent/"result.json",RESULT)
        log(f"RESULT ok={RESULT['ok']} failures={RESULT['failures']}")
    raise SystemExit(0 if RESULT.get("ok") else 1)
