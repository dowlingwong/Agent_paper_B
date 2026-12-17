#!/home/dwong/anaconda3/bin/python3
"""Task 42 addendum 5: one scripted all-112-campaign rehearsal of the refreshed v7 root.

Fresh test root copied from a staging copy of production root A. Test seeds only.
All 112 campaigns run through a4_job.py first-pair and continuation; forecast
digests, audit with the new gate, seal, summary (N comes out), copy to B; then
one arm missing is refused before the first fit.
"""
from __future__ import annotations
import copy, hashlib, json, os, re, shutil, socket, subprocess, sys, time
from pathlib import Path

REAL_ROOT = Path(os.environ.get("A4_TEST_REAL_ROOT", "/var/tmp/pbc-20261217-v7-staging"))
BUNDLE = Path(os.environ.get("A4_BUNDLE", "/tmp/pbc-20261217-42-add5-bundle"))
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PY = "/home/dwong/anaconda3/bin/python3"
PROD_ROOT = Path("/var/tmp/pbc-20261217-39-a4")
EXPECTED_CODE = os.environ.get("A4_EXPECTED_CODE", "37c2a3100ae38a81c36655b3a7821de93fb7aebc")
BASE = Path(sys.argv[1]).resolve()
ROOT = BASE / "root"
COPY_ROOT = BASE / "copyB"
DEPLOY = BASE / "deploy"
OUT = BASE / "out"
HOST = socket.gethostname().split(".")[0]
BASE.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

def utc(): return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
def log(msg): print(f"[{utc()}] {msg}", flush=True)
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""): h.update(b)
    return h.hexdigest()
def rj(p): return json.loads(Path(p).read_text())
def wj(p, obj):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")

RESULT = {"task": "compute/20261217-42-addendum5-all112", "mode": "scripted_all112_rehearsal",
          "host": HOST, "base": str(BASE), "started_utc": utc(), "checks": {}, "failures": []}
def check(name, cond, detail=None):
    RESULT["checks"][name] = {"ok": bool(cond), "detail": detail}
    if not cond: RESULT["failures"].append(name)
    log(("CHECK PASS " if cond else "CHECK FAIL ") + name + ("" if cond else f": {str(detail)[:500]}"))
    return bool(cond)

def base_env():
    env = os.environ.copy()
    env.update({
        "PATH": str(BASE / "fakebin") + ":" + env.get("PATH", ""),
        "PYTHONPATH": str(DEPLOY / "shim"),
        "AR_HARNESS_ROOT": str(HARNESS),
        "PYTHONDONTWRITEBYTECODE": "1",
        "A4_TEST_ROOT": str(ROOT),
        "A4_TEST_HARNESS": str(HARNESS),
        "A4_TEST_SLOW_FIRST_SECONDS": "0.000001",
    })
    return env

def run_script(name, script, args, *, env_extra=None, expect_rc=0, timeout=3600):
    env = base_env()
    if env_extra: env.update(env_extra)
    cmd = ["bash", str(script), *[str(a) for a in args]]
    log(f"RUN {name}: {cmd}")
    t0 = time.monotonic()
    p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
    elapsed = time.monotonic() - t0
    (OUT / f"{name}.out").write_text(p.stdout)
    (OUT / f"{name}.err").write_text(p.stderr)
    log(f"DONE {name}: rc={p.returncode} elapsed={elapsed:.1f}s")
    wj(OUT / f"{name}.rc.json", {"cmd": cmd, "rc": p.returncode, "elapsed_s": round(elapsed, 3)})
    check(f"{name}_returncode", expect_rc is None or p.returncode == expect_rc,
          {"rc": p.returncode, "expected": expect_rc, "stderr_tail": p.stderr[-800:], "stdout_tail": p.stdout[-500:]})
    return p

def attempt_dirs():
    base = ROOT / "batch-output" / "attempts"
    if not base.is_dir(): return []
    return sorted(p for p in base.glob("*/*/attempt-*") if p.is_dir())

def latest_terminals():
    out = {}
    for adir in attempt_dirs():
        rel = adir.relative_to(ROOT / "batch-output" / "attempts").parts
        key = (rel[0], rel[1]); n = int(rel[2].split("-", 1)[1])
        if key not in out or n > out[key][0]: out[key] = (n, adir)
    return {k: v[1] for k, v in out.items()}

def pair_check_files(root=None):
    r = Path(root or ROOT)
    return sorted((r / "batch-output" / "pair-checks").glob("*.json")) if (r / "batch-output" / "pair-checks").is_dir() else []

def dtool(mode, *args, root=None, input_bytes=None):
    r = Path(root or ROOT)
    cmd = [PY, "-B", str(r / "scripts" / "durable_copy.py"), mode, "--root", str(r), *[str(a) for a in args]]
    return subprocess.run(cmd, input=input_bytes, capture_output=True, timeout=600)

def _copy_rel_files(src_root, dst_root, rels):
    for rel in rels:
        src = Path(src_root) / rel; dst = Path(dst_root) / rel
        dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(src, dst)

def static_copy_b():
    COPY_ROOT.mkdir(parents=True, exist_ok=True)
    for fname in ("a4_job.py", "a4_start_check.py", "lease_runner.py", "launch_wrapper.py",
                  "pins-full.json", "pins-first-pair.json", "roster.json", "x_model.json",
                  "donor_counts_by_cell_and_fold.json", "folds.json", "observed.json",
                  "clientdeps.sha256"):
        if (ROOT / fname).is_file(): shutil.copy2(ROOT / fname, COPY_ROOT / fname)
    for sub in ("scripts", "data_cache_20261127T134927Z", "clientdeps"):
        src = ROOT / sub; dst = COPY_ROOT / sub
        if dst.exists(): shutil.rmtree(dst)
        if src.is_dir(): shutil.copytree(src, dst)
    if not (COPY_ROOT / "src").is_dir():
        shutil.copytree(ROOT / "src", COPY_ROOT / "src", symlinks=True)

def copy_pair_to_b(campaign_id):
    p = dtool("prepare-pair", "--campaign-id", campaign_id, root=ROOT)
    info = json.loads(p.stdout.decode())
    if p.returncode != 0 or not info.get("ok"):
        raise RuntimeError(f"prepare-pair failed: {p.stderr[-500:]}")
    filelist = [line for line in (ROOT / info["filelist"]).read_text().splitlines() if line]
    _copy_rel_files(ROOT, COPY_ROOT, filelist)
    for rel in (info["list"], info["filelist"]):
        dst = COPY_ROOT / rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / rel, dst)
    for root in (ROOT, COPY_ROOT):
        v = dtool("verify-list", "--list", info["list"], root=root)
        if v.returncode != 0: raise RuntimeError(f"verify-list failed at {root}: {v.stdout} {v.stderr}")
    receipt = {
        "schema": "paperb_a4_durable_copy_receipt/v1", "status": "verified",
        "campaign_id": campaign_id, "arms": info.get("arms") or {},
        "source_root": str(ROOT), "copy_root": str(COPY_ROOT),
        "digest_list_path": info["list"], "digest_list_sha256": info["list_sha256"],
        "filelist_path": info["filelist"], "filelist_sha256": sha(ROOT / info["filelist"]),
        "file_count": info["count"], "inventory_sha256": info["inventory_sha256"],
        "inventory_count": info["inventory_count"],
        "source_verify": {"ok": True}, "copy_verify": {"ok": True},
        "verified_utc": utc(),
    }
    raw = (json.dumps(receipt, indent=1, sort_keys=True, allow_nan=False) + "\n").encode()
    for root in (ROOT, COPY_ROOT):
        wr = dtool("write-receipt", "--name", campaign_id, root=root, input_bytes=raw)
        if wr.returncode != 0: raise RuntimeError(f"write-receipt failed at {root}: {wr.stderr}")
    return info, receipt

def sync_final_copy_b():
    static_copy_b()
    p = dtool("build-final-list", root=ROOT)
    info = json.loads(p.stdout.decode())
    if p.returncode != 0 or not info.get("ok"):
        raise RuntimeError(f"build-final-list failed: {p.stdout} {p.stderr}")
    filelist = [line for line in (ROOT / info["filelist"]).read_text().splitlines() if line]
    _copy_rel_files(ROOT, COPY_ROOT, filelist)
    for rel in (info["list"], info["filelist"]):
        dst = COPY_ROOT / rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(ROOT / rel, dst)
    for root in (ROOT, COPY_ROOT):
        v = dtool("verify-list", "--list", info["list"], root=root)
        if v.returncode != 0: raise RuntimeError(f"final verify-list failed at {root}: {v.stdout} {v.stderr}")
    return info

def tree_digests(d):
    out = {}
    for p in sorted(Path(d).rglob("*")):
        if p.is_file(): out[p.relative_to(d).as_posix()] = sha(p)
    return out

def main():
    # production root untouched before
    forbidden = ("batch-output", "audit", "start-checks", "lease-records", "service-records",
                 "service-logs", "r1_locks", "forecast-digests.json", "summary.json", "publication-list.json")
    check("production_root_untouched_before", not [n for n in forbidden if (PROD_ROOT / n).exists()])
    check("staging_root_source", (REAL_ROOT / "src").is_dir() and
          subprocess.check_output(["git", "-C", str(REAL_ROOT / "src"), "rev-parse", "HEAD"], text=True).strip() == EXPECTED_CODE,
          {"real_root": str(REAL_ROOT), "expected": EXPECTED_CODE})
    if ROOT.exists(): raise SystemExit(f"refusing existing test root {ROOT}")
    log(f"copy {REAL_ROOT} -> {ROOT}")
    subprocess.run(["cp", "-a", str(REAL_ROOT), str(ROOT)], check=True)
    check("test_src_head", subprocess.check_output(["git", "-C", str(ROOT / "src"), "rev-parse", "HEAD"], text=True).strip() == EXPECTED_CODE)
    check("test_src_clean", subprocess.check_output(["git", "-C", str(ROOT / "src"), "status", "--porcelain", "--untracked-files=all"], text=True).strip() == "")
    # patch scripts for test root and wrapper allowlist
    for script in sorted((ROOT / "scripts").glob("*.sh")):
        txt = script.read_text(); orig = txt
        for old in (str(REAL_ROOT), "/var/tmp/pbc-20261217-39-a4", "/work/dwong/pbc-20261217-39-a4/campaign-copy"):
            if old and old in txt: txt = txt.replace(old, str(ROOT))
        if txt != orig: script.write_text(txt)
        script.chmod(0o755)
    ALLOWED_PROD = 'ALLOWED_DURABLE_ROOTS = ("/var/tmp/pbc-20261217-39-a4", "/work/dwong/pbc-20261217-39-a4/campaign-copy")'
    wt = (ROOT / "launch_wrapper.py").read_text()
    check("wrapper_allowlist_exact", wt.count(ALLOWED_PROD) == 1)
    (ROOT / "launch_wrapper.py").write_text(wt.replace(ALLOWED_PROD, f'ALLOWED_DURABLE_ROOTS = ("{ROOT}", "{COPY_ROOT}")'))
    (ROOT / "launch_wrapper.py").chmod(0o755)
    # deploy test-only stand-ins
    DEPLOY.mkdir(parents=True, exist_ok=True); (DEPLOY / "shim").mkdir(parents=True, exist_ok=True)
    for f in ("stub_sidecar.py", "nvidia_smi.py", "fake_server.c", "sitecustomize.py"):
        shutil.copy2(BUNDLE / "deploy26" / f, DEPLOY / f)
    shutil.copy2(BUNDLE / "deploy26" / "sitecustomize.py", DEPLOY / "shim" / "sitecustomize.py")
    fakebin = BASE / "fakebin"; fakebin.mkdir(exist_ok=True)
    shutil.copy2(DEPLOY / "nvidia_smi.py", fakebin / "nvidia-smi"); (fakebin / "nvidia-smi").chmod(0o755)
    fake_model = BASE / "fake_model.gguf"; fake_model.write_bytes(b"test model bytes addendum5 all112 rehearsal\n")
    fake_server = BASE / "fake_server"
    subprocess.run(["gcc", "-O2", "-o", str(fake_server), str(DEPLOY / "fake_server.c")], check=True)
    fake_server.chmod(0o755)
    proposer_log = BASE / "proposer_requests.log"
    if proposer_log.exists(): proposer_log.unlink()

    sys.path.insert(0, str(HARNESS / "src")); sys.path.insert(0, str(ROOT / "src")); sys.path.insert(0, str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS); os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    from r1.c3 import a4_seed_roster as RS
    from r1.c3 import live_ablation as LA
    from r1.c3.serve import Pin, write_fake_pin

    def free_port():
        s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close(); return port
    prop_port = free_port(); side_port = free_port()
    while side_port == prop_port: side_port = free_port()
    prop_health = f"http://127.0.0.1:{prop_port}/health"
    sidecar_health_url = f"http://127.0.0.1:{side_port}/health"
    fake_sidecar_pin = write_fake_pin(BASE / "sidecar-pin")
    sc = {"url": f"http://127.0.0.1:{side_port}", "digest": Pin.load(fake_sidecar_pin).digest}

    roster = RS.build_roster(start_base=13_000_001, audit_base=13_200_001,
                             confirmation_block=(13_100_001, 13_100_427), seed=20261222)
    RS.check_roster(roster)
    check("test_roster_112_campaigns", len(roster["starts"]) == 56 and
          sum(len(s["arm_order"]) for s in roster["starts"]) == 112,
          {"starts": len(roster["starts"]), "arms": sum(len(s["arm_order"]) for s in roster["starts"])})
    real_start = set(range(11_000_001, 11_000_057)); real_audit = set(range(11_200_001, 11_200_561))
    test_start = {s["start_seed"] for s in roster["starts"]}
    test_audit = {a for s in roster["starts"] for a in s["audit_seeds"]}
    check("test_roster_no_real_seed", not (real_start & test_start) and not (real_audit & test_audit))
    roster_path = ROOT / "roster.json"; wj(roster_path, roster)
    first_start = roster["starts"][0]
    first_ids = [f"{first_start['campaign_id']}:{arm}" for arm in first_start["arm_order"]]
    full_ids = [f"{s['campaign_id']}:{arm}" for s in roster["starts"] for arm in s["arm_order"]]
    check("first_pair_two_and_full_112", len(first_ids) == 2 and len(full_ids) == 112 and
          set(first_ids) <= set(full_ids), {"first": first_ids})
    first_pair_campaigns = [s["campaign_id"] for s in roster["starts"] if set(f"{s['campaign_id']}:{a}" for a in s["arm_order"]) <= set(first_ids)]
    check("first_pair_one_start", len(first_pair_campaigns) == 1, first_pair_campaigns)
    first_campaign_id = first_pair_campaigns[0]

    # reduced test X model for all seven tasks
    tasks = sorted({s["task"] for s in roster["starts"]})
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base_features = list(LA.X_BASE_FEATURES); y = [1.0 / 12.0] * 12
    x_payload = {"schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "task42 addendum5 all112 rehearsal",
                 "features": features, "base_features": base_features,
                 "modes": ["append_only_summary", "none"], "second_mode": "none",
                 "k_neighbors": 20, "shrinkage": 10,
                 "tasks": {t: {"means": [0.0] * len(base_features), "sds": [1.0] * len(base_features),
                               "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y} for t in tasks}}
    x_model = ROOT / "x_model.json"; x_model.write_bytes(json.dumps(x_payload, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    observed = {"model": "NVIDIA L40S", "proposer_model": "gemma4_31b", "memory_check": "pass",
                "lease": False, "gpu_uuid": "GPU-TEST-PROPOSER", "driver": "570.211.01",
                "memory_total": 46068, "memory_free": 31000, "other_processes_start": 0,
                "other_processes_end": 0, "request": "task42 addendum5 all112 rehearsal",
                "scope": "tier-2 temp test", "environment_freeze": "fake", "host_class": HOST,
                "hostname": HOST, "real_host": HOST,
                "lease_path": str(ROOT / "r1_locks" / "GPU-TEST-PROPOSER.lock"),
                "chunk_start_utc": "2026-12-16T00:00:00Z"}
    observed_path = ROOT / "observed.json"; wj(observed_path, observed)
    at_rest_sha = sha(observed_path)
    base_pins = rj(REAL_ROOT / "pins-full.json")

    def make_pins(first_pair_file):
        doc = copy.deepcopy(base_pins)
        doc["code_commit"] = EXPECTED_CODE
        doc["repo_root"] = str(ROOT / "src"); doc["harness_root"] = str(HARNESS)
        doc["observed_path"] = str(observed_path); doc["durable_root"] = str(ROOT)
        doc["batch_output_root"] = str(ROOT / "batch-output")
        doc.pop("durable_root_storage", None); doc.pop("storage", None)
        doc["launch_wrapper"] = {"path": str(ROOT / "launch_wrapper.py"), "sha256": sha(ROOT / "launch_wrapper.py")}
        doc["lease_runner"] = {"path": str(ROOT / "lease_runner.py"), "sha256": sha(ROOT / "lease_runner.py")}
        cd_inv = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "clientdeps").rglob("*") if p.is_file())
        doc["clientdeps"] = {"path": str(ROOT / "clientdeps"), "list_path": str(ROOT / "clientdeps.sha256"),
                             "sha256": sha(ROOT / "clientdeps.sha256"), "file_count": len(cd_inv)}
        doc["audit_data_caches"] = copy.deepcopy(base_pins.get("audit_data_caches") or {})
        if doc["audit_data_caches"]:
            doc["audit_data_caches"]["root"] = str(ROOT / "data_cache_20261127T134927Z")
        doc["d3"]["data_cache_root"] = str(ROOT / "data_cache_20261127T134927Z")
        doc["lease_lock_dir"] = str(ROOT / "r1_locks"); doc["lease_record_dir"] = str(ROOT / "lease-records")
        doc["a4_pins"] = {"sidecar": {"url": sc["url"], "expected_digest": sc["digest"]},
                          "x_model": {"path": str(x_model), "sha256": sha(x_model)}}
        doc["bindings"] = {
            "x_model": {"path": str(x_model), "sha256": sha(x_model)},
            "donor_counts": {"path": str(ROOT / "donor_counts_by_cell_and_fold.json"), "sha256": sha(ROOT / "donor_counts_by_cell_and_fold.json")},
            "folds": {"path": str(ROOT / "folds.json"), "sha256": sha(ROOT / "folds.json")},
            "seed_registry": {"path": str(roster_path), "sha256": sha(roster_path)},
        }
        proposer_argv = [str(fake_server), "-m", str(fake_model), "--host", "127.0.0.1",
                         "--port", str(prop_port), "--alias", "gemma4_31b", "--log", str(proposer_log)]
        doc["runtime"] = {"proposer_model_path": str(fake_model), "proposer_server_path": str(fake_server),
                          "proposer_health_url": prop_health, "sidecar_health_url": sidecar_health_url,
                          "proposer_service_argv": proposer_argv,
                          "sidecar_service_argv": [PY, "-B", str(DEPLOY / "stub_sidecar.py"), str(BASE), str(side_port)]}
        d3 = doc["d3"]
        d3["proposer"]["base_url"] = f"http://127.0.0.1:{prop_port}/v1"
        d3["proposer"]["model_sha256"] = sha(fake_model)
        d3["route"]["llama_server_sha256"] = sha(fake_server)
        d3["route"]["server_argv"] = proposer_argv
        d3["route"]["host"] = HOST
        d3["route"]["cpu_affinity"] = "0-39"
        doc["memory"] = {"poll_seconds": 0.05, "proposer_gpu_uuid": "GPU-TEST-PROPOSER",
                         "sidecar_gpu_uuid": "GPU-TEST-SIDECAR", "proposer_min_free_mib": 23608,
                         "sidecar_min_free_mib": 11390, "proposer_running_min_free_mib": 2048,
                         "sidecar_running_min_free_mib": 2048}
        limits = dict(base_pins["limits"])
        limits["audit_fits"] = 40 if first_pair_file else 2240
        limits["max_attempts"] = 2
        doc["limits"] = limits
        doc["admissible_campaign_ids"] = list(first_ids if first_pair_file else full_ids)
        doc["first_pair_campaign_ids"] = list(first_ids)
        return doc
    pins_first_path = ROOT / "pins-first-pair.json"; pins_full_path = ROOT / "pins-full.json"
    wj(pins_first_path, make_pins(True)); wj(pins_full_path, make_pins(False))
    check("test_pins_written", pins_full_path.is_file() and pins_first_path.is_file())

    # start services
    run_script("00_start_services", ROOT / "scripts" / "start_services.sh", [], timeout=180)
    check("observed_restored_after_start", sha(observed_path) == at_rest_sha)
    # first pair
    p = run_script("01_first_pair", ROOT / "scripts" / "start_first_pair.sh",
                   ["test-job-all112-first"], timeout=3600)
    br1 = rj(ROOT / "batch-output" / "batch_result.json") if (ROOT / "batch-output" / "batch_result.json").is_file() else None
    check("first_pair_complete", p.returncode == 0 and br1 is not None and br1.get("status") == "COMPLETE"
          and br1.get("campaigns_total") == 2 and br1.get("campaigns_completed") == 2
          and len(br1.get("pair_checks", [])) == 1 and all(x.get("status") == "pass" for x in br1.get("pair_checks", [])),
          {"result": {k: br1.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")} if br1 else None})
    check("observed_restored_after_first_pair", sha(observed_path) == at_rest_sha)
    check("first_pair_pair_hours_before_recorded",
          any((ROOT / "start-checks").glob("pair-hours-first-pair-test-job-all112-first-*.json")))
    # copy first pair to B
    static_copy_b()
    _, pair_receipt = copy_pair_to_b(first_campaign_id)
    check("first_pair_copy_to_B", pair_receipt.get("status") == "verified")
    # continuation for the remaining 110 campaigns
    p = run_script("02_continuation", ROOT / "scripts" / "start_continuation.sh",
                   ["test-job-all112-cont"], timeout=7200)
    br2 = rj(ROOT / "batch-output" / "batch_result.json") if (ROOT / "batch-output" / "batch_result.json").is_file() else None
    latest = latest_terminals()
    check("continuation_112_complete", p.returncode == 0 and br2 is not None and br2.get("status") == "COMPLETE"
          and br2.get("campaigns_total") == 112 and br2.get("campaigns_completed") == 112
          and len(latest) == 112,
          {"result": {k: br2.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")} if br2 else None,
           "latest_count": len(latest)})
    terminals_ok = 0
    for key, adir in latest.items():
        term = rj(adir / "terminal.json") if (adir / "terminal.json").is_file() else {}
        if term.get("status") == "COMPLETE": terminals_ok += 1
    check("all_112_terminals_complete", terminals_ok == 112, {"complete": terminals_ok, "expected": 112})
    pcs = pair_check_files()
    pc_ok = 0
    for f in pcs:
        try:
            d = rj(f)
            if d.get("status") == "pass": pc_ok += 1
        except Exception:
            pass
    check("all_56_pair_checks_pass", len(pcs) == 56 and pc_ok == 56, {"files": len(pcs), "pass": pc_ok})
    check("observed_restored_after_continuation", sha(observed_path) == at_rest_sha)
    # final durable copy list and copy to B
    info_copy = sync_final_copy_b()
    check("final_copy_to_B_verified", info_copy.get("ok") is True and
          (ROOT / "durable-copy" / "records.sha256").is_file() and
          (COPY_ROOT / "durable-copy" / "records.sha256").is_file(),
          {"count": info_copy.get("count"), "list_sha256": info_copy.get("list_sha256")})
    RESULT["final_copy"] = {"count": info_copy.get("count"), "list_sha256": info_copy.get("list_sha256")}

    # forecast digests
    fd_job = "test-job-all112-fd"
    fd_cmd = [PY, "-B", str(ROOT / "lease_runner.py"),
              "--pins", str(ROOT / "pins-full.json"), "--observed", str(ROOT / "observed.json"),
              "--lock-dir", str(ROOT / "r1_locks"), "--record-dir", str(ROOT / "lease-records"),
              "--job-id", fd_job, "--",
              PY, "-B", str(ROOT / "launch_wrapper.py"), "job", "forecast-digests", fd_job,
              "--out", str(ROOT / "forecast-digests.json")]
    log(f"RUN 03_forecast_digests: {fd_cmd}")
    pfd = subprocess.run(fd_cmd, env=base_env(), capture_output=True, text=True, timeout=600)
    (OUT / "03_forecast_digests.out").write_text(pfd.stdout)
    (OUT / "03_forecast_digests.err").write_text(pfd.stderr)
    log(f"DONE 03_forecast_digests: rc={pfd.returncode}")
    check("forecast_digests_returncode", pfd.returncode == 0,
          {"rc": pfd.returncode, "stderr_tail": pfd.stderr[-800:], "stdout_tail": pfd.stdout[-500:]})
    fd_path = ROOT / "forecast-digests.json"
    fd_doc = rj(fd_path) if fd_path.is_file() else None
    check("forecast_digests_112_entries", fd_doc is not None and fd_doc.get("schema") == "paperb_a4_forecast_digests/v1"
          and fd_doc.get("entry_count") == 112 and len(fd_doc.get("entries", [])) == 112,
          {"entry_count": (fd_doc or {}).get("entry_count")})
    check("observed_restored_after_forecast_digests", sha(observed_path) == at_rest_sha)
    RESULT["forecast_digests"] = {"sha256": sha(fd_path) if fd_path.is_file() else None,
                                  "entry_count": (fd_doc or {}).get("entry_count")}

    # publish forecast-digests in local fixture origin/coord/coordinator
    publication_bare = BASE / "publication.git"
    publication_repo = BASE / "publication-repo"
    subprocess.run(["git", "init", "--bare", "-q", str(publication_bare)], check=True)
    subprocess.run(["git", "init", "-q", str(publication_repo)], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "config", "user.name", "test"], check=True)
    pub_rel = "reports/20261217-42-all112-rehearsal/forecast-digests.json"
    pub_dest = publication_repo / pub_rel; pub_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(fd_path, pub_dest)
    subprocess.run(["git", "-C", str(publication_repo), "add", pub_rel], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "commit", "-q", "-m", "publish all112 forecast digests"], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "branch", "-M", "coordinator"], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "push", "-q", str(publication_bare),
                    "coordinator:refs/heads/coord/coordinator"], check=True)
    PUB_COMMIT = subprocess.check_output(["git", "-C", str(publication_repo), "rev-parse", "HEAD"], text=True).strip()
    subprocess.run(["git", "-C", str(ROOT / "src"), "remote", "set-url", "origin", str(publication_bare)], check=True)
    subprocess.run(["git", "-C", str(ROOT / "src"), "update-ref", "-d", "refs/remotes/origin/coord/coordinator"], check=False)
    subprocess.run(["git", "-C", str(ROOT / "src"), "fetch", "-q", "origin",
                    "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"], check=True)
    RESULT["forecast_digests_publication"] = {"commit": PUB_COMMIT, "path": pub_rel}

    # audit with the new complete gate (112 assigned arms)
    audit_job = "test-job-all112-audit"
    p_audit = run_script("04_audit", ROOT / "scripts" / "run_audit.sh",
                         [audit_job, "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}"],
                         timeout=3600)
    check("observed_restored_after_audit", sha(observed_path) == at_rest_sha)
    audit_dir = ROOT / "audit" / audit_job
    audit_doc = rj(audit_dir / "out" / "audit_records.json") if (audit_dir / "out" / "audit_records.json").is_file() else None
    fits = (audit_doc or {}).get("audit_fits", {})
    check("audit_complete_112", p_audit.returncode == 0 and audit_doc is not None
          and audit_doc.get("status") == "COMPLETE"
          and len(audit_doc.get("starts", [])) == 56 and len(audit_doc.get("campaigns", [])) == 112
          and fits.get("planned") == 1680 and fits.get("used") == 1680 and fits.get("started_this_run") == 1680
          and all(c.get("status") == "COMPLETE" for c in audit_doc.get("campaigns", [])),
          {"rc": p_audit.returncode, "status": (audit_doc or {}).get("status"),
           "audit_fits": fits, "starts": len((audit_doc or {}).get("starts", [])),
           "campaigns": len((audit_doc or {}).get("campaigns", [])),
           "stderr_tail": (p_audit.stdout + p_audit.stderr)[-500:]})
    seal_path = audit_dir / "audit-seal.json"
    check("audit_seal_written", seal_path.is_file())
    RESULT["audit"] = {"job_id": audit_job,
                       "audit_records_sha256": sha(audit_dir / "out" / "audit_records.json") if (audit_dir / "out" / "audit_records.json").is_file() else None,
                       "seal_sha256": sha(seal_path) if seal_path.is_file() else None,
                       "fits": fits,
                       "audit_dir_files": len(tree_digests(audit_dir)) if audit_dir.is_dir() else 0}
    # audit dir copied to B with equal digests
    copy_audit = COPY_ROOT / "audit" / audit_job
    if copy_audit.exists(): shutil.rmtree(copy_audit)
    shutil.copytree(audit_dir, copy_audit)
    da, db = tree_digests(audit_dir), tree_digests(copy_audit)
    check("audit_copy_to_B_equal_digests", len(da) > 0 and da == db,
          {"files": len(da), "map_sha256": hashlib.sha256(json.dumps(da, sort_keys=True).encode()).hexdigest()})
    RESULT["audit_copy_to_B"] = {"files": len(da), "equal": da == db}

    # publish audit seal and run summary
    seal_rel = "reports/20261217-42-all112-rehearsal/audit-seal.json"
    seal_dest = publication_repo / seal_rel; seal_dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(seal_path, seal_dest)
    subprocess.run(["git", "-C", str(publication_repo), "add", seal_rel], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "commit", "-q", "-m", "publish all112 audit seal"], check=True)
    subprocess.run(["git", "-C", str(publication_repo), "push", "-q", str(publication_bare),
                    "coordinator:refs/heads/coord/coordinator"], check=True)
    SEAL_COMMIT = subprocess.check_output(["git", "-C", str(publication_repo), "rev-parse", "HEAD"], text=True).strip()
    summary_path = ROOT / "summary.json"
    constants_path = ROOT / "src" / "docs/r1/reports/d3_g2_20261127/d3_constants.json"
    constants_sha = base_pins["d3"]["constants"]["sha256"]
    p_sum = run_script("05_summary", ROOT / "scripts" / "run_blinded_summary.sh",
                       ["test-job-all112-summary",
                        "--audit-seal-commit", f"{SEAL_COMMIT}:{seal_rel}",
                        "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                        "--audits", audit_dir / "out" / "audit_records.json",
                        "--audit-sums", audit_dir / "out" / "SHA256SUMS",
                        "--roster", roster_path,
                        "--plan", audit_dir / "audit-plan.json",
                        "--plan-sha256", sha(audit_dir / "audit-plan.json"),
                        "--constants", constants_path,
                        "--constants-sha256", constants_sha,
                        "--pins", pins_full_path,
                        "--out", summary_path], timeout=1200)
    summary_doc = rj(summary_path) if summary_path.is_file() else None
    check("summary_ok_N_comes_out", p_sum.returncode == 0 and summary_doc is not None
          and summary_doc.get("status") == "OK"
          and summary_doc.get("assigned_arm_count") == 112 and summary_doc.get("valid_arm_count") == 112
          and summary_doc.get("complete_pair_count") == 56 and summary_doc.get("support_count") == 56
          and isinstance(summary_doc.get("starts_total"), int) and summary_doc.get("starts_total") > 0
          and summary_doc.get("upper_planning_sd") is not None and summary_doc.get("pooled_rms_sd") is not None,
          {"rc": p_sum.returncode, "status": (summary_doc or {}).get("status"),
           "starts_total": (summary_doc or {}).get("starts_total"),
           "starts_per_task": (summary_doc or {}).get("starts_per_task"),
           "assigned": (summary_doc or {}).get("assigned_arm_count"),
           "valid": (summary_doc or {}).get("valid_arm_count"),
           "pairs": (summary_doc or {}).get("complete_pair_count"),
           "stderr_tail": (p_sum.stdout + p_sum.stderr)[-500:]})
    RESULT["summary"] = {"sha256": sha(summary_path) if summary_path.is_file() else None,
                         "status": (summary_doc or {}).get("status"),
                         "starts_total": (summary_doc or {}).get("starts_total"),
                         "starts_per_task": (summary_doc or {}).get("starts_per_task"),
                         "assigned_arm_count": (summary_doc or {}).get("assigned_arm_count"),
                         "valid_arm_count": (summary_doc or {}).get("valid_arm_count"),
                         "complete_pair_count": (summary_doc or {}).get("complete_pair_count")}
    # copy summary-related/audit seal? copy to B as final copy plus audit copy already done.
    # missing-arm case: move one arm aside on the completed root, rebuild the durable
    # final list, run the audit with the full pins -> must be refused before the first fit;
    # then restore the arm and rebuild the final list to leave the complete root intact.
    tasks_root = ROOT / "batch-output" / "attempts"
    all_latest = []
    for cdir in sorted(p for p in tasks_root.iterdir() if p.is_dir()):
        for adir in sorted(p for p in cdir.iterdir() if p.is_dir()):
            atts = sorted(p for p in adir.glob("attempt-*") if p.is_dir())
            if atts: all_latest.append((cdir.name, adir.name, atts[-1]))
    miss_cid, miss_arm, miss_dir = sorted(all_latest)[-1]
    moved = BASE / "moved-arm"
    if moved.exists(): shutil.rmtree(moved)
    moved.parent.mkdir(parents=True, exist_ok=True)
    summary_sha_before = sha(summary_path) if summary_path.is_file() else None
    shutil.move(str(miss_dir), str(moved))
    dc = subprocess.run([PY, "-B", str(ROOT / "scripts" / "durable_copy.py"),
                         "build-final-list", "--root", str(ROOT)],
                        capture_output=True, text=True, env=base_env(), timeout=600)
    check("missing_arm_copy_list_rebuilt", dc.returncode == 0, {"stderr_tail": dc.stderr[-400:]})
    miss_job = "test-job-all112-missing-arm"
    miss_cmd = ["bash", str(ROOT / "scripts" / "run_audit.sh"), miss_job,
                "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}"]
    log(f"RUN 06_missing_arm_audit: {miss_cmd}")
    t0 = time.monotonic()
    pm = subprocess.run(miss_cmd, env=base_env(), capture_output=True, text=True, timeout=600)
    elapsed = time.monotonic() - t0
    (OUT / "06_missing_arm.out").write_text(pm.stdout)
    (OUT / "06_missing_arm.err").write_text(pm.stderr)
    log(f"DONE 06_missing_arm_audit: rc={pm.returncode} elapsed={elapsed:.1f}s")
    combined = pm.stdout + pm.stderr
    miss_audit_dir = ROOT / "audit" / miss_job
    # restore the moved arm and rebuild the complete list before final checks
    shutil.move(str(moved), str(miss_dir))
    dc2 = subprocess.run([PY, "-B", str(ROOT / "scripts" / "durable_copy.py"),
                          "build-final-list", "--root", str(ROOT)],
                         capture_output=True, text=True, env=base_env(), timeout=600)
    check("missing_arm_root_restored",
          miss_dir.is_dir() and dc2.returncode == 0 and sha(summary_path) == summary_sha_before,
          {"moved_restored": miss_dir.is_dir(), "list_rc": dc2.returncode})
    check("missing_arm_refused_before_first_fit",
          pm.returncode != 0 and "audit refused" in combined and not miss_audit_dir.exists(),
          {"rc": pm.returncode, "removed": f"{miss_cid}:{miss_arm}",
           "stdout_tail": pm.stdout[-500:], "stderr_tail": pm.stderr[-800:],
           "audit_dir_exists": miss_audit_dir.exists()})
    # check no fit output under missing root audit job
    fit_files = list((ROOT / "audit").rglob(f"{miss_job}*")) if (ROOT / "audit").is_dir() else []
    check("missing_arm_no_audit_output", not fit_files, [str(x) for x in fit_files[:5]])
    RESULT["missing_arm"] = {"removed": f"{miss_cid}:{miss_arm}", "rc": pm.returncode,
                             "stdout_tail": pm.stdout[-500:], "stderr_tail": pm.stderr[-800:]}

    # stop services
    pstop = run_script("07_stop_services", ROOT / "scripts" / "stop_services.sh", [], timeout=120)
    check("stop_services_rc", pstop.returncode == 0)
    # ensure no test processes remain
    subs = []
    for name in ("fake_server", "stub_sidecar", "pair_hours_watchdog", "allocation_backstop"):
        r = subprocess.run(["pgrep", "-af", str(BASE / name)], capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if line.strip() and str(os.getpid()) not in line and str(ROOT) in line:
                subs.append(line)
    check("no_test_processes_remaining", not subs, subs[:5])
    # production untouched after
    check("production_root_untouched_after", not [n for n in forbidden if (PROD_ROOT / n).exists()])
    return 0

try:
    rc = main()
except Exception as exc:
    RESULT["failures"].append("exception")
    RESULT["exception"] = f"{type(exc).__name__}: {exc}"
    import traceback; traceback.print_exc()
    try:
        if (ROOT / "scripts" / "stop_services.sh").is_file():
            subprocess.run(["bash", str(ROOT / "scripts" / "stop_services.sh")],
                           env=base_env(), capture_output=True, text=True, timeout=60)
    except Exception:
        pass
    rc = 1
finally:
    RESULT["finished_utc"] = utc()
    RESULT["ok"] = not RESULT["failures"]
    wj(BASE / "result.json", RESULT)
    log(f"RESULT ok={RESULT['ok']} failures={RESULT['failures']}")
raise SystemExit(0 if RESULT.get("ok") else 1)
