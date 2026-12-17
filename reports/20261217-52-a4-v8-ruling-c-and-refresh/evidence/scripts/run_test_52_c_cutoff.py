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

# ---- Card -52 C: real audit scope cutoff plant -----------------------------
CUTOFF_SECONDS = 28.5
CUTOFF_HOURS = CUTOFF_SECONDS / 3600.0
A4_RESULT_TASK = "compute/20261217-52"
AUDIT_RESULT_NAME = "test-job-52-c-cutoff-audit"
FORBIDDEN_PUBLICATION_TOKENS = (
    "run_receipts.jsonl", "private_errors.jsonl", "cache.jsonl",
    "audit-scratch", "/scratch/", "scratch/", ".pickle",
)

def _file_meta(path):
    p = Path(path)
    st = p.stat()
    return {"path": str(p), "mode": oct(st.st_mode & 0o777),
            "size": st.st_size, "sha256": sha(p) if p.is_file() else None}

def _iter_proc_cmdline_contains(needle: str):
    out = []
    nb = needle.encode()
    for d in Path("/proc").iterdir():
        if not d.name.isdigit():
            continue
        try:
            raw = (d / "cmdline").read_bytes()
        except Exception:
            continue
        if nb in raw:
            pid = int(d.name)
            if pid == os.getpid():
                continue
            out.append({"pid": pid, "cmdline": raw.replace(b"\0", b" ").decode("utf-8", "replace")[:300]})
    return out

def _top_a4_audit_snapshot():
    hits = []
    for base in (Path("/tmp"), Path("/var/tmp")):
        try:
            for p in sorted(base.glob("a4-audit-*")):
                hits.append(str(p))
        except OSError:
            pass
    return hits

def prepare_pair_and_forecast(fx, env):
    start = fx["start"]
    p = run("c00_start_services", ["bash", str(ROOT/"scripts"/"start_services.sh")], env=env, timeout=180)
    check("c_services_started", p.returncode == 0, {"rc": p.returncode, "tail": (p.stdout+p.stderr)[-400:]})
    p1 = run("c01_first_pair", ["bash", str(ROOT/"scripts"/"start_first_pair.sh"), "test-job-52-c-first"], env=env, timeout=1800)
    br = rj(ROOT/"batch-output"/"batch_result.json") if (ROOT/"batch-output"/"batch_result.json").is_file() else None
    check("c_first_pair_complete", p1.returncode == 0 and br is not None and br.get("status") == "COMPLETE"
          and br.get("campaigns_total") == 2 and br.get("campaigns_completed") == 2
          and len(br.get("pair_checks", [])) == 1 and all(x.get("status") == "pass" for x in br.get("pair_checks", [])),
          {"rc": p1.returncode, "result": {k: br.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")} if br else None,
           "pair_checks": br.get("pair_checks") if br else None})
    p2 = run("c02_build_final_list", [PY, "-B", str(ROOT/"scripts"/"durable_copy.py"), "build-final-list", "--root", str(ROOT)], env=env, timeout=300)
    info = json.loads(p2.stdout) if p2.stdout.strip() else {}
    p2v = run("c02_verify_final_list", [PY, "-B", str(ROOT/"scripts"/"durable_copy.py"), "verify-list", "--root", str(ROOT), "--list", "durable-copy/records.sha256"], env=env, timeout=300)
    inv = json.loads(p2v.stdout) if p2v.stdout.strip() else {}
    check("c_complete_digest_list", p2.returncode == 0 and info.get("ok") is True and p2v.returncode == 0 and inv.get("ok") is True and info.get("inventory_count", 0) > 0,
          {"count": info.get("inventory_count"), "list_sha256": info.get("list_sha256")})
    fd_job = "test-job-52-c-fd"
    fd_cmd = [PY, "-B", str(ROOT/"lease_runner.py"), "--pins", str(ROOT/"pins-full.json"), "--observed", str(ROOT/"observed.json"),
              "--lock-dir", str(ROOT/"r1_locks"), "--record-dir", str(ROOT/"lease-records"),
              "--job-id", fd_job, "--", PY, "-B", str(ROOT/"launch_wrapper.py"), "job", "forecast-digests", fd_job,
              "--out", str(ROOT/"forecast-digests.json")]
    pfd = run("c03_forecast_digests", fd_cmd, env=env, timeout=600)
    check("c_forecast_digests", pfd.returncode == 0 and (ROOT/"forecast-digests.json").is_file(), {"rc": pfd.returncode, "tail": (pfd.stdout+pfd.stderr)[-400:]})
    pub_bare = BASE/"publication.git"; pub_repo = BASE/"publication-repo"
    if not pub_bare.exists():
        subprocess.run(["git", "init", "--bare", "-q", str(pub_bare)], check=True)
        subprocess.run(["git", "init", "-q", str(pub_repo)], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "config", "user.email", "test@example.com"], check=True)
        subprocess.run(["git", "-C", str(pub_repo), "config", "user.name", "test"], check=True)
    pub_rel = "reports/20261217-52-rehearsal/forecast-digests.json"
    dest = pub_repo/pub_rel; dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT/"forecast-digests.json", dest)
    subprocess.run(["git", "-C", str(pub_repo), "add", pub_rel], check=True)
    subprocess.run(["git", "-C", str(pub_repo), "commit", "-q", "-m", "publish forecast digests task52 c"], check=True)
    subprocess.run(["git", "-C", str(pub_repo), "branch", "-M", "coordinator"], check=True)
    subprocess.run(["git", "-C", str(pub_repo), "push", "-q", str(pub_bare), "coordinator:refs/heads/coord/coordinator"], check=True)
    pub_commit = subprocess.check_output(["git", "-C", str(pub_repo), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(ROOT/"src"), "remote", "set-url", "origin", str(pub_bare)], check=True)
    subprocess.run(["git", "-C", str(ROOT/"src"), "update-ref", "-d", "refs/remotes/origin/coord/coordinator"], check=False)
    subprocess.run(["git", "-C", str(ROOT/"src"), "fetch", "-q", "origin", "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"], check=True)
    fx["PUB_COMMIT"] = pub_commit; fx["pub_rel"] = pub_rel
    return fx

def main():
    prod_bad = [n for n in ("batch-output", "audit", "start-checks", "lease-records", "service-records", "service-logs", "r1_locks", "forecast-digests.json", "summary.json", "publication-list.json") if (PROD_ROOT/n).exists()]
    check("production_root_untouched_before", not prod_bad, prod_bad)
    prod_entries_before = sorted(p.name for p in PROD_ROOT.iterdir()) if PROD_ROOT.is_dir() else []
    prod_pins_before = {n: sha(PROD_ROOT/n) for n in ("pins-full.json", "pins-first-pair.json", "scripts/allocation_scope.py")}
    expected_code = build_root(ROOT, NEW_A4, BASE)
    expected_scope = os.environ.get("A4_EXPECTED_SCOPE_SHA256")
    expected_env_code = os.environ.get("A4_EXPECTED_CODE")
    check("candidate_code",
          len(expected_code) == 40
          and (expected_env_code is None or expected_code == expected_env_code),
          {"head": expected_code, "expected_env": expected_env_code})
    check("candidate_allocation_scope_new",
          (expected_scope is None or sha(ROOT/"scripts"/"allocation_scope.py") == expected_scope)
          and sha(ROOT/"scripts"/"allocation_scope.py") == sha(BUNDLE/"stage30"/"scripts"/"allocation_scope.py"),
          {"root_sha256": sha(ROOT/"scripts"/"allocation_scope.py"),
           "bundle_sha256": sha(BUNDLE/"stage30"/"scripts"/"allocation_scope.py"),
           "expected": expected_scope})
    check("candidate_run_audit_final",
          sha(ROOT/"scripts"/"run_audit.sh") == "ea86679352d50b7db4af6de2d8db8a8906e5b8d9f0bb49b953d51f555924e7ba",
          {"run_audit_sha256": sha(ROOT/"scripts"/"run_audit.sh")})
    fx = setup_fixture(BASE, ROOT, expected_code)
    RESULT["task"] = A4_RESULT_TASK
    RESULT["mode"] = "c_real_audit_scope_cutoff_plant"
    RESULT["code_commit"] = expected_code
    # shorten only the test root's audit CPU allowance so the kernel scope ends mid-fit
    pins_path = ROOT/"pins-full.json"
    pins_doc = rj(pins_path)
    pins_doc["limits"]["audit_cpu_hours"] = CUTOFF_HOURS
    wj(pins_path, pins_doc)
    RESULT["cutoff_seconds"] = CUTOFF_SECONDS
    RESULT["test_pins_full_sha256"] = sha(pins_path)
    env = base_env()
    fx = prepare_pair_and_forecast(fx, env)
    start = fx["start"]
    attempt_dirs = [ROOT/"batch-output"/"attempts"/start["campaign_id"]/a/"attempt-01" for a in start["arm_order"]]
    forecast_ref = f"{fx['PUB_COMMIT']}:{fx['pub_rel']}"
    audit_job = AUDIT_RESULT_NAME
    audit_dir = ROOT/"audit"/audit_job
    if audit_dir.exists():
        raise SystemExit(f"refusing existing audit dir {audit_dir}")
    pre_tmp = _top_a4_audit_snapshot()
    # valid prior fixture used only for the while-live refusal test (keeps that check
    # independent of how long the real audit takes to create its own state file)
    prior_live = ROOT/"audit"/"prior-live-fixture"
    prior_live.mkdir(parents=True, exist_ok=True)
    wj(prior_live/"audit_records.json", {"audit_cpu": {"used_child_cpu_seconds": 0.0}, "audit_fits": {"used": 0}})
    wj(prior_live/"audit_fits_state.json", {"charged_cpu_seconds": 0.0, "fits_started": 0, "fits_limit": 2240})
    out_first = OUT/"cutoff_audit.out"; err_first = OUT/"cutoff_audit.err"
    cmd_first = ["bash", str(ROOT/"scripts"/"run_audit.sh"), audit_job,
                 "--forecast-digests-commit", forecast_ref,
                 "--campaign", str(attempt_dirs[0]), "--campaign", str(attempt_dirs[1])]
    t_launch = time.time()
    log(f"RUN cutoff audit: {cmd_first}")
    with open(out_first, "w") as fo, open(err_first, "w") as fe:
        p_first = subprocess.Popen(cmd_first, env=env, stdout=fo, stderr=fe, text=True)
    # wait for the audit scope record (startup can be slow under host load)
    end_wait = time.time() + 150
    scope_rec = None
    while time.time() < end_wait:
        cand = []
        for r in sorted((ROOT/"lease-records").glob("allocation-scope-*.json")):
            try:
                d = rj(r)
            except Exception:
                continue
            if d.get("mode") == "audit" and Path(str(d.get("script") or "")).name == "run_audit.sh":
                cand.append((r, d))
        if cand:
            scope_rec = cand[-1]
            break
        if p_first.poll() is not None:
            break
        time.sleep(0.05)
    check("cutoff_scope_record", scope_rec is not None
          and abs(float(scope_rec[1].get("seconds", -1)) - CUTOFF_SECONDS) < 1.0
          and scope_rec[1].get("mode") == "audit",
          {"record_path": str(scope_rec[0]) if scope_rec else None,
           "record": scope_rec[1] if scope_rec else None})
    first_unit = scope_rec[1]["unit"] if scope_rec else ""
    first_scope_path = scope_rec[0] if scope_rec else None
    # wait until that scope is active before asking for the while-live refusal
    active = False
    end_wait = time.time() + 60
    while time.time() < end_wait and first_unit:
        st = subprocess.run(["systemctl", "--user", "is-active", first_unit],
                            capture_output=True, text=True).stdout.strip()
        if st == "active":
            active = True
            break
        if p_first.poll() is not None:
            break
        time.sleep(0.05)
    check("cutoff_scope_active", active, {"unit": first_unit})
    # repeat attempt while the earlier scope lives -> must refuse
    cmd_live = ["bash", str(ROOT/"scripts"/"run_audit.sh"), audit_job + "-repeat-live",
                "--forecast-digests-commit", forecast_ref,
                "--prior-audit-dir", str(prior_live),
                "--campaign", str(attempt_dirs[0]), "--campaign", str(attempt_dirs[1])]
    live_err = None
    try:
        p_live = subprocess.run(cmd_live, env=env, capture_output=True, text=True, timeout=60)
        live_rc = p_live.returncode; live_stderr = p_live.stderr
    except subprocess.TimeoutExpired as exc:
        live_rc = None; live_stderr = str(exc); live_err = f"timeout"
    recs_after_live = sorted((ROOT/"lease-records").glob("allocation-scope-*.json"))
    audit_recs_after_live = []
    for r in recs_after_live:
        try:
            d = rj(r)
        except Exception:
            continue
        if d.get("mode") == "audit" and Path(str(d.get("script") or "")).name == "run_audit.sh":
            audit_recs_after_live.append(r.name)
    check("repeat_refused_while_scope_lives",
          live_rc == 2
          and "earlier run_audit scope is still active" in (live_stderr or "")
          and len(audit_recs_after_live) == 1
          and not (ROOT/"audit"/(audit_job + "-repeat-live")).exists(),
          {"rc": live_rc, "stderr": (live_stderr or "")[-500:], "error": live_err,
           "audit_scope_records": audit_recs_after_live})
    state_path = audit_dir/"out"/"audit_fits_state.json"
    # wait for the cutoff to end the first audit
    try:
        rc_first = p_first.wait(timeout=90)
    except Exception:
        try: p_first.kill()
        except Exception: pass
        rc_first = None
    t_end = time.time()
    wj(OUT/"cutoff_audit.rc.json", {"cmd": cmd_first, "rc": rc_first, "launched_epoch": t_launch,
                                    "ended_epoch": t_end, "status": "cutoff_scope"})
    RESULT["cutoff_rc"] = rc_first
    RESULT["cutoff_wall_seconds"] = round(t_end - t_launch, 3)
    # observe systemd state and cgroup after cutoff
    unit_state = subprocess.run(["systemctl", "--user", "is-active", first_unit], capture_output=True, text=True).stdout.strip()
    cg_raw = subprocess.run(["systemctl", "--user", "show", "-p", "ControlGroup", "--value", first_unit], capture_output=True, text=True).stdout.strip()
    cg_dir = (Path("/sys/fs/cgroup") / cg_raw.lstrip("/")) if cg_raw else None
    cg_exists = bool(cg_dir) and cg_dir.exists()
    cg_procs = None
    if cg_exists:
        try:
            cg_procs = (cg_dir/"cgroup.procs").read_bytes().strip().decode()
        except Exception as exc:
            cg_procs = f"ERR:{type(exc).__name__}"
    check("cutoff_scope_ended", unit_state in ("inactive", "failed") and not cg_procs,
          {"unit": first_unit, "state": unit_state, "control_group": cg_raw,
           "cgroup_exists": cg_exists, "cgroup_procs": cg_procs})
    RESULT["cutoff_systemd_state"] = unit_state
    RESULT["cutoff_cgroup"] = {"control_group": cg_raw, "exists": cg_exists, "procs": cg_procs}
    live_procs = _iter_proc_cmdline_contains(str(audit_dir))
    check("no_audit_process_left", not live_procs, {"processes": live_procs})
    # inspect state file after cutoff
    post_state = rj(state_path) if state_path.is_file() else None
    post_state_meta = _file_meta(state_path) if state_path.is_file() else None
    check("state_file_keeps_started_fit_charge",
          post_state is not None and int(post_state.get("fits_started", 0)) >= 1
          and float(post_state.get("charged_cpu_seconds", 0)) > 0
          and post_state_meta["mode"] == "0o600",
          {"state": post_state, "meta": post_state_meta})
    RESULT["post_cutoff_state"] = post_state
    RESULT["post_cutoff_state_meta"] = post_state_meta
    # fit result files and modes
    a4_left = sorted(ROOT.rglob("a4-audit-*"))
    left_meta = []
    for p in a4_left:
        meta = _file_meta(p)
        meta["parent"] = str(p.parent)
        meta["parent_mode"] = oct(p.parent.stat().st_mode & 0o777)
        left_meta.append(meta)
    inside_audit = all(str(p).startswith(str(audit_dir) + os.sep) for p in a4_left)
    modes_ok = all(m["mode"] == "0o600" and m["parent_mode"] == "0o700" for m in left_meta)
    check("fit_result_files_only_below_audit_folder",
          inside_audit and (not left_meta or modes_ok),
          {"files": left_meta, "inside_audit_folder": inside_audit})
    RESULT["result_files_after_cutoff"] = left_meta
    post_tmp = _top_a4_audit_snapshot()
    new_tmp = sorted(set(post_tmp) - set(pre_tmp))
    check("no_a4_audit_files_in_tmp_or_var_tmp_top",
          not new_tmp, {"before": pre_tmp, "after": post_tmp, "new": new_tmp})
    check("no_a4_audit_files_under_tmp",
          not list(Path("/tmp").rglob("a4-audit-*")), {"hits": [str(p) for p in Path("/tmp").rglob("a4-audit-*")]})
    # repeat after cutoff: earlier scope no longer blocks; scope gets the remainder
    cmd_after = ["bash", str(ROOT/"scripts"/"run_audit.sh"), audit_job + "-repeat-after",
                 "--forecast-digests-commit", forecast_ref,
                 "--prior-audit-dir", str(audit_dir),
                 "--campaign", str(attempt_dirs[0]), "--campaign", str(attempt_dirs[1])]
    try:
        p_after = run("c_repeat_after_cutoff", cmd_after, env=env, timeout=240)
        p_after_rc = p_after.returncode
        p_after_stderr = p_after.stderr
    except subprocess.TimeoutExpired as exc:
        p_after = None
        p_after_rc = None
        p_after_stderr = str(exc)
    after_recs = []
    for r in sorted((ROOT/"lease-records").glob("allocation-scope-*.json")):
        if first_scope_path is not None and r.name == first_scope_path.name:
            continue
        try:
            d = rj(r)
        except Exception:
            continue
        if d.get("mode") == "audit" and Path(str(d.get("script") or "")).name == "run_audit.sh":
            after_recs.append((r, d))
    after_doc = after_recs[-1][1] if after_recs else {}
    charged = float((post_state or {}).get("charged_cpu_seconds", 0))
    expected_rem = max(0.0, CUTOFF_SECONDS - charged)
    remainder_ok = (bool(after_recs) and after_doc.get("mode") == "audit"
                    and abs(float(after_doc.get("used_audit_cpu_seconds", -1)) - charged) < 1e-6
                    and abs(float(after_doc.get("seconds", -1)) - expected_rem) < 0.5)
    check("repeat_after_cutoff_admitted_with_remainder",
          remainder_ok,
          {"rc": p_after_rc, "record": after_doc, "charged": charged,
           "expected_remainder": expected_rem, "records": [str(r) for r, _ in after_recs],
           "stderr_tail": (p_after_stderr or "")[-400:]})
    RESULT["repeat_after_cutoff"] = {"rc": p_after_rc, "record": after_doc,
                                     "charged": charged, "expected_remainder": expected_rem}
    # publication list must contain no receipts/cache/scratch files
    p_pub = run("c_make_publication_list", ["bash", str(ROOT/"scripts"/"make_publication_list.sh"), "test-job-52-c-publist"], env=env, timeout=180)
    pub_path = ROOT/"publication-list.json"
    pub_doc = rj(pub_path) if pub_path.is_file() else None
    entries = (pub_doc or {}).get("entries") or []
    forbidden_hits = []
    for e in entries:
        rel = str(e.get("relative", ""))
        low = rel.lower()
        if any(tok in low for tok in FORBIDDEN_PUBLICATION_TOKENS) or low.startswith("audit/"):
            forbidden_hits.append(rel)
    cats = {}
    for e in entries:
        cats[e.get("category", "?")] = cats.get(e.get("category", "?"), 0) + 1
    check("publication_list_no_private_or_scratch_files",
          p_pub.returncode == 0 and pub_doc is not None and len(entries) > 0 and not forbidden_hits,
          {"rc": p_pub.returncode, "entry_count": len(entries), "categories": cats,
           "forbidden_hits": forbidden_hits[:20], "stderr_tail": p_pub.stderr[-300:]})
    RESULT["publication_list"] = {"path": str(pub_path), "meta": _file_meta(pub_path) if pub_path.is_file() else None,
                                  "entry_count": len(entries), "categories": cats,
                                  "forbidden_hits": forbidden_hits}
    # stop services and test servers
    try:
        p_stop = run("c99_stop_services", ["bash", str(ROOT/"scripts"/"stop_services.sh")], env=env, timeout=120)
        RESULT["stop_services_rc"] = p_stop.returncode
    except Exception as exc:
        RESULT["stop_services_error"] = str(exc)
    for name in ("fake_server", "stub_sidecar_42.py"):
        subprocess.run(["pkill", "-f", str(BASE/name)], capture_output=True)
    # production root untouched after
    prod_bad = [n for n in ("batch-output", "audit", "start-checks", "lease-records", "service-records", "service-logs", "r1_locks", "forecast-digests.json", "summary.json", "publication-list.json") if (PROD_ROOT/n).exists()]
    prod_entries_after = sorted(p.name for p in PROD_ROOT.iterdir()) if PROD_ROOT.is_dir() else []
    prod_pins_after = {n: sha(PROD_ROOT/n) for n in ("pins-full.json", "pins-first-pair.json", "scripts/allocation_scope.py")}
    old_code = subprocess.check_output(["git", "-C", str(PROD_ROOT/"src"), "rev-parse", "HEAD"], text=True).strip()
    check("production_root_untouched_after",
          not prod_bad and prod_entries_before == prod_entries_after
          and prod_pins_before == prod_pins_after
          and old_code == "e65f9afeee06545f5d1305f472d3d49b93b70b4c",
          {"bad": prod_bad, "entries_equal": prod_entries_before == prod_entries_after,
           "pins_equal": prod_pins_before == prod_pins_after, "code": old_code})
    return 0

if __name__ == "__main__":
    try:
        rc = main()
    except Exception as exc:
        RESULT["failures"].append("exception"); RESULT["exception"] = f"{type(exc).__name__}: {exc}"
        import traceback; traceback.print_exc()
        try:
            subprocess.run(["bash", str(ROOT/"scripts"/"stop_services.sh")], capture_output=True, timeout=60)
        except Exception:
            pass
        rc = 1
    finally:
        RESULT["finished_utc"] = utc(); RESULT["ok"] = not RESULT["failures"]
        wj(RESULT_BASE/"result.json", RESULT)
        log(f"RESULT ok={RESULT['ok']} failures={RESULT['failures']}")
    raise SystemExit(0 if RESULT.get("ok") else 1)
