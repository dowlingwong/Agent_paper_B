#!/home/dwong/anaconda3/bin/python3
"""One scripted run of the real §4A root scripts in a throwaway /tmp copy (compute/20261216-23).

Fake nvidia-smi, scripted manager/worker, deterministic audit runner and stub sidecar only.
No GPU, real model, service, real roster seed, real root write or sealed data access.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REAL_ROOT = Path("/work/dwong/pbc-20261216-19-a4")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PY = "/home/dwong/anaconda3/bin/python3"
BASE = Path(sys.argv[1]).resolve()
ROOT = BASE / "root"
DEPLOY = BASE / "deploy"
STAGE = BASE / "stage"
OUT = BASE / "out"
BASE.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg):
    print(f"[{utc()}] {msg}", flush=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def read_json(path):
    return json.loads(Path(path).read_text())


RESULT = {"task": "compute/20261216-24", "mode": "scripted_tmp_run", "host": socket.gethostname(),
          "base": str(BASE), "started_utc": utc(), "checks": {}, "failures": []}


def check(name, cond, detail=None):
    RESULT["checks"][name] = {"ok": bool(cond), "detail": detail}
    if not cond:
        RESULT["failures"].append(name)
        log(f"CHECK FAIL {name}: {detail}")
    else:
        log(f"CHECK PASS {name}")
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
    })
    return env


def run_script(name, script, args, *, env_extra=None, expect_rc=0, timeout=600):
    env = base_env()
    if env_extra is not None:
        env.update(env_extra)
    cmd = ["bash", str(script), *[str(a) for a in args]]
    log(f"RUN {name}: {cmd}")
    t0 = time.monotonic()
    proc = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)
    elapsed = time.monotonic() - t0
    (OUT / f"{name}.out").write_text(proc.stdout)
    (OUT / f"{name}.err").write_text(proc.stderr)
    log(f"DONE {name}: rc={proc.returncode} elapsed={elapsed:.1f}s")
    write_json(OUT / f"{name}.rc.json", {"cmd": cmd, "rc": proc.returncode,
                                         "elapsed_s": round(elapsed, 3)})
    check(f"{name}_returncode", expect_rc is None or proc.returncode == expect_rc,
          {"rc": proc.returncode, "expected": expect_rc,
           "stderr_tail": proc.stderr[-600:], "stdout_tail": proc.stdout[-400:]})
    return proc


def attempt_dirs():
    base = ROOT / "batch-output" / "attempts"
    if not base.is_dir():
        return []
    return sorted(p for p in base.glob("*/*/attempt-*") if p.is_dir())


def latest_terminals():
    out = {}
    for adir in attempt_dirs():
        rel = adir.relative_to(ROOT / "batch-output" / "attempts").parts
        key = (rel[0], rel[1])
        n = int(rel[2].split("-", 1)[1])
        if key not in out or n > out[key][0]:
            out[key] = (n, adir)
    return {k: v[1] for k, v in out.items()}


def pair_hours_receipt(tag, job_id):
    fs = sorted((ROOT / "start-checks").glob(f"pair-hours-{tag}-{job_id}-*.json"))
    return read_json(fs[-1]) if fs else None


def main():
    # ---------------------------------------------------------------- setup root copy
    if ROOT.exists():
        raise SystemExit(f"refusing existing test root {ROOT}")
    log(f"copying real root {REAL_ROOT} -> {ROOT}")
    subprocess.run(["cp", "-a", str(REAL_ROOT), str(ROOT)], check=True)
    EXPECTED_CODE = subprocess.check_output(
        ["git", "-C", str(REAL_ROOT / "src"), "rev-parse", "HEAD"], text=True).strip()
    RESULT["code_commit"] = EXPECTED_CODE
    shutil.copy2(STAGE / "a4_job.py", ROOT / "a4_job.py")
    shutil.copy2(STAGE / "lease_runner.py", ROOT / "lease_runner.py")
    (ROOT / "lease_runner.py").chmod(0o755)
    for sname in ("resume_after_stop.sh", "run_audit.sh", "start_services.sh", "stop_services.sh"):
        src_script = STAGE / "scripts" / sname
        if src_script.is_file():
            shutil.copy2(src_script, ROOT / "scripts" / sname)
            (ROOT / "scripts" / sname).chmod(0o755)
    (ROOT / "a4_job.py").chmod(0o755)
    for script in sorted((ROOT / "scripts").glob("*.sh")):
        txt = script.read_text()
        if str(REAL_ROOT) in txt:
            script.write_text(txt.replace(str(REAL_ROOT), str(ROOT)))
        script.chmod(0o755)
    head = subprocess.check_output(["git", "-C", str(ROOT / "src"), "rev-parse", "HEAD"], text=True).strip()
    porcelain = subprocess.check_output(
        ["git", "-C", str(ROOT / "src"), "status", "--porcelain", "--untracked-files=all"], text=True).strip()
    check("test_src_head_matches_real_root", head == EXPECTED_CODE, {"head": head, "expected": EXPECTED_CODE})
    check("test_src_clean", porcelain == "", porcelain)
    check("launch_wrapper_digest_kept",
          sha(ROOT / "launch_wrapper.py") == "d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b",
          sha(ROOT / "launch_wrapper.py"))
    check("lease_runner_digest_staged",
          sha(ROOT / "lease_runner.py") == sha(STAGE / "lease_runner.py"),
          {"root": sha(ROOT / "lease_runner.py"), "stage": sha(STAGE / "lease_runner.py")})
    check("stage_matches_deployed_real_root",
          sha(STAGE / "a4_job.py") == sha(REAL_ROOT / "a4_job.py")
          and all(sha(STAGE / "scripts" / n) == sha(REAL_ROOT / "scripts" / n)
                  for n in ("resume_after_stop.sh", "run_audit.sh", "start_services.sh", "stop_services.sh")),
          {"a4_job": sha(STAGE / "a4_job.py"),
           "scripts": {n: sha(STAGE / "scripts" / n)
                       for n in ("resume_after_stop.sh", "run_audit.sh", "start_services.sh", "stop_services.sh")}})
    RESULT["new_digests"] = {
        "a4_job.py": sha(STAGE / "a4_job.py"),
        "lease_runner.py": sha(STAGE / "lease_runner.py"),
        "scripts/resume_after_stop.sh": sha(STAGE / "scripts" / "resume_after_stop.sh"),
    }
    for sname in ("run_audit.sh", "start_services.sh", "stop_services.sh"):
        if (STAGE / "scripts" / sname).is_file():
            RESULT["new_digests"][f"scripts/{sname}"] = sha(STAGE / "scripts" / sname)
    RESULT["new_digests"]["deploy/shim/sitecustomize.py"] = sha(DEPLOY / "shim" / "sitecustomize.py")
    RESULT["test_copy_digests"] = {
        "scripts/resume_after_stop.sh": sha(ROOT / "scripts" / "resume_after_stop.sh"),
        "scripts/run_audit.sh": sha(ROOT / "scripts" / "run_audit.sh"),
        "scripts/start_services.sh": sha(ROOT / "scripts" / "start_services.sh"),
        "scripts/stop_services.sh": sha(ROOT / "scripts" / "stop_services.sh"),
    }
    log(f"new digests {RESULT['new_digests']}")

    # ---------------------------------------------------------------- build fake environment
    fakebin = BASE / "fakebin"
    fakebin.mkdir(exist_ok=True)
    shutil.copy2(DEPLOY / "nvidia_smi.py", fakebin / "nvidia-smi")
    (fakebin / "nvidia-smi").chmod(0o755)
    fake_model = BASE / "fake_model.gguf"
    fake_model.write_bytes(b"test model bytes for compute/20261216-23; not a model\n")
    fake_server = BASE / "fake_server"
    subprocess.run(["gcc", "-O2", "-o", str(fake_server), str(DEPLOY / "fake_server.c")], check=True)
    fake_server.chmod(0o755)

    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(ROOT / "src"))
    sys.path.insert(0, str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    from r1.c3 import a4_pilot_batch as PB
    from r1.c3 import a4_seed_roster as RS
    from r1.c3 import live_ablation as LA
    from r1.c3.serve import Pin, write_fake_pin

    server_proc = None
    sidecar_proc = None
    try:
        # choose fake ports and sidecar identity; start_services.sh starts them from the test pins
        def free_port():
            s = socket.socket()
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
            s.close()
            return port

        prop_port = free_port()
        side_port = free_port()
        while side_port == prop_port:
            side_port = free_port()
        prop_health = f"http://127.0.0.1:{prop_port}/health"
        fake_sidecar_pin = write_fake_pin(BASE / "sidecar-pin")
        sc = {"url": f"http://127.0.0.1:{side_port}", "digest": Pin.load(fake_sidecar_pin).digest}
        sidecar_health_url = f"http://127.0.0.1:{side_port}/health"
        log(f"fake service endpoints proposer={prop_health} sidecar={sc}")

        # test roster with fresh seeds (not the real roster)
        roster = RS.build_roster(start_base=13_000_001, audit_base=13_200_001,
                                 confirmation_block=(13_100_001, 13_100_427), seed=20261222)
        RS.check_roster(roster)
        roster_path = ROOT / "roster.json"
        write_json(roster_path, roster)
        real_start_seeds = set(range(11_000_001, 11_000_057))
        test_start_seeds = {s["start_seed"] for s in roster["starts"]}
        check("test_roster_no_real_seed", not (real_start_seeds & test_start_seeds),
              {"test_start_block": roster["start_block"], "test_audit_block": roster["audit_block"]})
        log(f"test roster {roster['roster_sha256']} start_block={roster['start_block']}")

        # test X model payload
        features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
        base_features = list(LA.X_BASE_FEATURES)
        y = [1.0 / 12.0] * 12
        x_payload = {
            "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "scripted temp test",
            "features": features, "base_features": base_features,
            "modes": ["append_only_summary", "none"], "second_mode": "none",
            "k_neighbors": 20, "shrinkage": 10,
            "tasks": {"digits_mlp": {"means": [0.0] * len(base_features),
                                     "sds": [1.0] * len(base_features),
                                     "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y}},
        }
        x_model = ROOT / "x_model.json"
        x_model.write_bytes(json.dumps(x_payload, sort_keys=True, separators=(",", ":")) .encode() + b"\n")

        # observed at rest
        observed = {
            "model": "NVIDIA L40S", "proposer_model": "gemma4_31b", "memory_check": "pass",
            "lease": False, "gpu_uuid": "GPU-TEST-PROPOSER", "driver": "570.211.01",
            "memory_total": 46068, "memory_free": 31000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "scripted temp test", "scope": "tier-2 temp test",
            "environment_freeze": "fake", "host_class": "deepthought",
            "lease_path": str(ROOT / "r1_locks" / "GPU-TEST-PROPOSER.lock"),
            "chunk_start_utc": "2026-12-16T00:00:00Z",
        }
        observed_path = ROOT / "observed.json"
        write_json(observed_path, observed)
        at_rest_sha = sha(observed_path)

        full_ids = [f"{s['campaign_id']}:{arm}" for s in roster["starts"][:2] for arm in s["arm_order"]]
        first_ids = full_ids[:2]
        assert len(full_ids) == 4 and len(first_ids) == 2
        first_start = roster["starts"][0]
        second_start = roster["starts"][1]
        fail_campaign = first_start["campaign_id"]
        fail_arm = first_start["arm_order"][1]
        log(f"first pair ids {first_ids}; fail target {fail_campaign}:{fail_arm} attempt 1")

        base_pins = read_json(REAL_ROOT / "pins-full.json")

        def make_pins(first_pair_file):
            doc = copy.deepcopy(base_pins)
            doc["code_commit"] = EXPECTED_CODE
            doc["repo_root"] = str(ROOT / "src")
            doc["harness_root"] = str(HARNESS)
            doc["observed_path"] = str(observed_path)
            doc["durable_root"] = str(ROOT)
            doc["batch_output_root"] = str(ROOT / "batch-output")
            doc.pop("durable_root_storage", None)
            doc.pop("storage", None)
            doc["launch_wrapper"] = {"path": str(ROOT / "launch_wrapper.py"),
                                     "sha256": sha(ROOT / "launch_wrapper.py")}
            doc["lease_runner"] = {"path": str(ROOT / "lease_runner.py"),
                                   "sha256": sha(ROOT / "lease_runner.py")}
            doc["lease_lock_dir"] = str(ROOT / "r1_locks")
            doc["lease_record_dir"] = str(ROOT / "lease-records")
            doc["a4_pins"] = {
                "sidecar": {"url": sc["url"], "expected_digest": sc["digest"]},
                "x_model": {"path": str(x_model), "sha256": sha(x_model)},
            }
            doc["bindings"] = {
                "x_model": {"path": str(x_model), "sha256": sha(x_model)},
                "donor_counts": {"path": str(ROOT / "donor_counts_by_cell_and_fold.json"),
                                 "sha256": sha(ROOT / "donor_counts_by_cell_and_fold.json")},
                "folds": {"path": str(ROOT / "folds.json"), "sha256": sha(ROOT / "folds.json")},
                "seed_registry": {"path": str(roster_path), "sha256": sha(roster_path)},
            }
            proposer_argv = [str(fake_server), "-m", str(fake_model), "--host", "127.0.0.1",
                             "--port", str(prop_port), "--alias", "gemma4_31b"]
            doc["runtime"] = {
                "proposer_model_path": str(fake_model),
                "proposer_server_path": str(fake_server),
                "proposer_health_url": prop_health,
                "sidecar_health_url": sidecar_health_url,
                "proposer_service_argv": proposer_argv,
                "sidecar_service_argv": [PY, "-B", str(DEPLOY / "stub_sidecar.py"), str(BASE), str(side_port)],
            }
            d3 = doc["d3"]
            d3["proposer"]["base_url"] = f"http://127.0.0.1:{prop_port}/v1"
            d3["proposer"]["model_sha256"] = sha(fake_model)
            d3["route"]["llama_server_sha256"] = sha(fake_server)
            d3["route"]["server_argv"] = proposer_argv
            d3["route"]["host"] = "deepthought"
            d3["route"]["cpu_affinity"] = "0-39"
            doc["memory"] = {
                "poll_seconds": 0.05,
                "proposer_gpu_uuid": "GPU-TEST-PROPOSER",
                "sidecar_gpu_uuid": "GPU-TEST-SIDECAR",
                "proposer_min_free_mib": 23608,
                "sidecar_min_free_mib": 11390,
                "proposer_running_min_free_mib": 2048,
                "sidecar_running_min_free_mib": 2048,
            }
            limits = dict(base_pins["limits"])
            limits["audit_fits"] = 40 if first_pair_file else 2240
            limits["max_attempts"] = 2
            doc["limits"] = limits
            doc["admissible_campaign_ids"] = list(first_ids if first_pair_file else full_ids)
            doc["first_pair_campaign_ids"] = list(first_ids)
            return doc

        pins_first_path = ROOT / "pins-first-pair.json"
        pins_full_path = ROOT / "pins-full.json"
        write_json(pins_first_path, make_pins(True))
        write_json(pins_full_path, make_pins(False))
        pins_first_sha = sha(pins_first_path)
        pins_full_sha = sha(pins_full_path)
        check("test_pins_load",
              PB.load_pins(pins_first_path)[0]["code_commit"] == EXPECTED_CODE
              and PB.load_pins(pins_full_path)[0]["repo_root"] == str(ROOT / "src")
              and PB.load_pins(pins_first_path)[0]["limits"]["audit_fits"] == 40
              and PB.load_pins(pins_full_path)[0]["limits"]["audit_fits"] == 2240,
              {"pins_first_sha256": pins_first_sha, "pins_full_sha256": pins_full_sha})

        # dry-run plans (read only)
        plan_full = PB.run_batch(roster_path, pins_full_path, ROOT / "never-full",
                                 dry_run=True, repo_root=ROOT / "src", harness_root=HARNESS)
        plan_first = PB.run_batch(roster_path, pins_first_path, ROOT / "never-first",
                                  dry_run=True, repo_root=ROOT / "src", harness_root=HARNESS)
        full_map = {(m["campaign_id"], m["arm"]): m["manifest_sha256"] for m in plan_full["manifests"]}
        first_map = {(m["campaign_id"], m["arm"]): m["manifest_sha256"] for m in plan_first["manifests"]}
        check("dryruns_counts_and_common_digests",
              plan_full["campaigns"] == 4 and plan_first["campaigns"] == 2
              and all(full_map[k] == first_map[k] for k in first_map) and not (ROOT / "never-full").exists()
              and not (ROOT / "never-first").exists(),
              {"full": plan_full["campaigns"], "first": plan_first["campaigns"]})
        write_json(OUT / "dryrun.json", {"full": plan_full, "first": plan_first})

        # ------------------------------------------------------------ 0 service records gate (planted)
        service_dir = ROOT / "service-records"

        p_none = run_script("00a_no_service_record", ROOT / "scripts" / "start_first_pair.sh",
                            ["test-job-24-no-service"], expect_rc=1)
        combined_none = p_none.stdout + p_none.stderr
        check("planted_no_service_record_refused",
              "service-records has no open start record for proposer" in combined_none
              and not (ROOT / "batch-output").exists(),
              {"rc": p_none.returncode, "tail": combined_none[-500:]})

        run_script("00b_start_services_a", ROOT / "scripts" / "start_services.sh", [], expect_rc=0)
        start_files = sorted(service_dir.glob("service-start-*.json"))
        by_service = {}
        for path in start_files:
            doc = read_json(path)
            by_service.setdefault(doc.get("service"), []).append((path, doc))
        check("planted_start_services_records",
              set(by_service) == {"proposer", "sidecar"}
              and all(d.get("event") == "start" and d.get("started_utc") and d.get("host")
                      and type(d.get("pid")) is int and d.get("pid") > 0
                      and type(d.get("start_ticks")) is int and d.get("start_ticks") > 0
                      and Path(f"/proc/{d['pid']}/stat").is_file()
                      for _p, d in (by_service.get("proposer", []) + by_service.get("sidecar", []))),
              {"records": {k: [(str(p), d.get("pid")) for p, d in v] for k, v in by_service.items()}})
        sidecar_start_path, sidecar_start_doc = by_service["sidecar"][-1]
        held_record = BASE / "held_sidecar_start.json"
        shutil.move(str(sidecar_start_path), str(held_record))
        p_one = run_script("00c_one_of_two_service_records", ROOT / "scripts" / "start_first_pair.sh",
                           ["test-job-24-one-service"], expect_rc=1)
        combined_one = p_one.stdout + p_one.stderr
        check("planted_one_of_two_service_records_refused",
              "service-records has no open start record for sidecar" in combined_one
              and not (ROOT / "batch-output").exists(),
              {"rc": p_one.returncode, "tail": combined_one[-500:]})
        shutil.move(str(held_record), str(sidecar_start_path))

        os.kill(sidecar_start_doc["pid"], signal.SIGKILL)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline and Path(f"/proc/{sidecar_start_doc['pid']}").exists():
            time.sleep(0.05)
        p_dead = run_script("00d_dead_service_process", ROOT / "scripts" / "start_first_pair.sh",
                            ["test-job-24-dead-service"], expect_rc=1)
        combined_dead = p_dead.stdout + p_dead.stderr
        check("planted_dead_service_process_refused",
              f"service sidecar process {sidecar_start_doc['pid']}" in combined_dead
              and "is not alive" in combined_dead
              and not (ROOT / "batch-output").exists(),
              {"rc": p_dead.returncode, "tail": combined_dead[-500:]})
        run_script("00e_stop_services_a", ROOT / "scripts" / "stop_services.sh", [], expect_rc=0)
        stop_files = sorted(service_dir.glob("service-stop-*.json"))
        check("planted_stop_services_records",
              len(stop_files) == 2
              and {read_json(q).get("service") for q in stop_files} == {"proposer", "sidecar"},
              [str(q) for q in stop_files])

        # ------------------------------------------------------------ 0f services for the scripted run
        run_script("00f_start_services_main", ROOT / "scripts" / "start_services.sh", [], expect_rc=0)
        time.sleep(1.1)
        service_dir = ROOT / "service-records"
        # verify the open start records and the live process start ticks
        latest_starts = {}
        for path in sorted(service_dir.glob("service-start-*.json")):
            doc = read_json(path)
            latest_starts[doc.get("service")] = (path, doc)
        def proc_ticks_live(pid):
            try:
                stat = Path(f"/proc/{pid}/stat").read_text()
                rest = stat[stat.rindex(")") + 2:].split()
                return rest[0], int(rest[19])
            except Exception:
                return None, None
        check("planted_start_services_records_main",
              set(latest_starts) == {"proposer", "sidecar"}
              and all(d.get("event") == "start" and d.get("started_utc")
                      and d.get("host") == socket.gethostname()
                      and proc_ticks_live(d.get("pid"))[0] not in (None, "Z", "X")
                      and proc_ticks_live(d.get("pid"))[1] == d.get("start_ticks")
                      for _p, d in latest_starts.values()),
              {"records": {k: (str(p), d.get("pid"), d.get("start_ticks"))
                           for k, (p, d) in latest_starts.items()}})
        prop_rec = latest_starts["proposer"][1]
        exe = os.readlink(f"/proc/{prop_rec['pid']}/exe")
        argv = Path(f"/proc/{prop_rec['pid']}/cmdline").read_bytes().split(b"\0")
        argv = [x.decode() for x in argv if x]
        check("fake_proposer_identity",
              Path(exe).resolve() == fake_server.resolve() and argv and Path(argv[0]).resolve() == fake_server.resolve()
              and "-m" in argv and argv[argv.index("-m") + 1] == str(fake_model),
              {"pid": prop_rec["pid"], "exe": exe, "argv": argv})

        # ------------------------------------------------------------ 1 first pair + service loss
        env_fail = {"A4_TEST_FAIL_CAMPAIGN": fail_campaign, "A4_TEST_FAIL_ARM": fail_arm,
                    "A4_TEST_FAIL_ATTEMPT": "1"}
        p1 = run_script("01_first_pair", ROOT / "scripts" / "start_first_pair.sh",
                        ["test-job-23-first"], env_extra=env_fail, expect_rc=0)
        check("observed_restored_after_first_pair", sha(observed_path) == at_rest_sha,
              {"sha": sha(observed_path), "at_rest": at_rest_sha})
        ph_first = pair_hours_receipt("first-pair", "test-job-23-first")
        check("first_pair_pair_hours_before_recorded",
              ph_first is not None and ph_first.get("schema") == "paperb_a4_pair_hours_before/v1"
              and ph_first.get("pair_hours_before", 0) > 0
              and "proposer" in ph_first.get("service_records", {}).get("service_keys", [])
              and "sidecar" in ph_first.get("service_records", {}).get("service_keys", [])
              and set(ph_first.get("running_services", {})) == {"proposer", "sidecar"}
              and ph_first.get("current_lease_running_record"),
              ph_first)
        rel_first = sorted((ROOT / "lease-records").glob("lease-release-test-job-23-first-*.json"))
        rel_first_doc = read_json(rel_first[-1]) if rel_first else None
        check("lease_release_records_guardian_end",
              rel_first_doc is not None and rel_first_doc.get("guardian_end_record_path")
              and Path(rel_first_doc["guardian_end_record_path"]).is_file()
              and rel_first_doc.get("guardian_end_record_sha256")
              == sha(Path(rel_first_doc["guardian_end_record_path"])),
              {"guardian_end": rel_first_doc.get("guardian_end_record_path") if rel_first_doc else None})
        attempts = attempt_dirs()
        dirs = sorted(p.relative_to(ROOT / "batch-output" / "attempts").as_posix() for p in attempts)
        c1 = f"{first_start['campaign_id']}/{first_start['arm_order'][0]}"
        c2 = f"{first_start['campaign_id']}/{first_start['arm_order'][1]}"
        start2_prefixes = [f"{second_start['campaign_id']}/{a}" for a in second_start["arm_order"]]
        check("first_pair_attempt_layout",
              dirs == sorted([f"{c1}/attempt-01", f"{c2}/attempt-01", f"{c2}/attempt-02"])
              and not any(d.startswith(tuple(start2_prefixes)) for d in dirs),
              dirs)
        br1 = read_json(ROOT / "batch-output" / "batch_result.json")
        check("first_pair_batch_result",
              br1.get("status") == "COMPLETE" and br1.get("campaigns_total") == 2
              and br1.get("campaigns_completed") == 2 and br1.get("attempts_run") == 3,
              {k: br1.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")})
        t_c1 = read_json(ROOT / "batch-output" / "attempts" / c1 / "attempt-01" / "terminal.json")
        t_c2_1 = read_json(ROOT / "batch-output" / "attempts" / c2 / "attempt-01" / "terminal.json")
        t_c2_2 = read_json(ROOT / "batch-output" / "attempts" / c2 / "attempt-02" / "terminal.json")
        check("second_campaign_service_loss_retry",
              t_c1.get("status") == "COMPLETE"
              and t_c2_1.get("status") == "INFRASTRUCTURE_STOP"
              and t_c2_1.get("stop_class") == "service_lost"
              and t_c2_1.get("retry_allowed") is True
              and "SidecarLost" in str(t_c2_1.get("error"))
              and t_c2_2.get("status") == "COMPLETE"
              and (ROOT / "batch-output" / "attempts" / c2 / "attempt-01" / "chunk" / "campaigns" /
                   first_start["campaign_id"] / "snapshots" / "final.json").is_file(),
              {"c1": t_c1.get("status"), "c2a1": t_c2_1.get("status"),
               "c2a1_stop": t_c2_1.get("stop_class"), "c2a1_retry": t_c2_1.get("retry_allowed"),
               "c2a2": t_c2_2.get("status")})
        RESULT["first_pair_terminals"] = {
            "campaign1_attempt1_sha256": sha(ROOT / "batch-output" / "attempts" / c1 / "attempt-01" / "terminal.json"),
            "campaign2_attempt1_sha256": sha(ROOT / "batch-output" / "attempts" / c2 / "attempt-01" / "terminal.json"),
            "campaign2_attempt2_sha256": sha(ROOT / "batch-output" / "attempts" / c2 / "attempt-02" / "terminal.json"),
        }

        # ------------------------------------------------------------ 2 resume first-pair boundary
        before_attempts = {p.relative_to(ROOT).as_posix() for p in attempt_dirs()}
        before_term_sha = {p.relative_to(ROOT).as_posix(): sha(p / "terminal.json")
                           for p in attempt_dirs() if (p / "terminal.json").is_file()}
        run_script("02_resume_first_pair", ROOT / "scripts" / "resume_after_stop.sh",
                   ["test-job-23-resume-first", "first-pair"], expect_rc=0)
        after_attempts = {p.relative_to(ROOT).as_posix() for p in attempt_dirs()}
        after_term_sha = {p.relative_to(ROOT).as_posix(): sha(p / "terminal.json")
                          for p in attempt_dirs() if (p / "terminal.json").is_file()}
        br2 = read_json(ROOT / "batch-output" / "batch_result.json")
        check("resume_first_pair_no_next_start",
              after_attempts == before_attempts
              and len({p.split("/attempt-")[0] for p in after_attempts}) == 2
              and not any(d.startswith(tuple(start2_prefixes)) for d in after_attempts)
              and br2.get("status") == "COMPLETE" and br2.get("campaigns_total") == 2
              and br2.get("campaigns_completed") == 2 and br2.get("attempts_run") == 0,
              {"attempt_dirs": sorted(after_attempts),
               "batch_result": {k: br2.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")}})
        check("resume_first_pair_kept_campaign_terminals", after_term_sha == before_term_sha,
              {"before_count": len(before_term_sha), "after_count": len(after_term_sha)})
        check("observed_restored_after_resume_first", sha(observed_path) == at_rest_sha, sha(observed_path))
        ph_resume_first = pair_hours_receipt("resume-first-pair", "test-job-23-resume-first")
        check("resume_first_pair_pair_hours_before_monotone",
              ph_resume_first is not None
              and ph_resume_first.get("pair_hours_before", 0) >= ph_first.get("pair_hours_before", 0),
              {"first": ph_first.get("pair_hours_before") if ph_first else None,
               "resume_first": ph_resume_first.get("pair_hours_before") if ph_resume_first else None})
        resume_receipts = sorted((ROOT / "start-checks").glob("resume-test-job-23-resume-first-*.json"))
        check("resume_first_start_check_receipt",
              len(resume_receipts) == 1 and read_json(resume_receipts[0]).get("pass") is True,
              [str(p) for p in resume_receipts])

        # ------------------------------------------------------------ 3 resume full before continuation refused
        before_attempts = {p.relative_to(ROOT).as_posix() for p in attempt_dirs()}
        before_br = sha(ROOT / "batch-output" / "batch_result.json")
        before_receipts = sorted(p.name for p in (ROOT / "start-checks").glob("*.json"))
        p3 = run_script("03_resume_full_early", ROOT / "scripts" / "resume_after_stop.sh",
                        ["test-job-23-resume-full-early", "full"], expect_rc=1)
        combined3 = p3.stdout + p3.stderr
        after_receipts = sorted(p.name for p in (ROOT / "start-checks").glob("*.json"))
        check("resume_full_before_continuation_refused",
              "full resume refused" in combined3 and "continuation has not been started" in combined3
              and {p.relative_to(ROOT).as_posix() for p in attempt_dirs()} == before_attempts
              and sha(ROOT / "batch-output" / "batch_result.json") == before_br
              and after_receipts == before_receipts
              and sha(observed_path) == at_rest_sha,
              {"rc": p3.returncode, "message": combined3[-500:]})
        RESULT["resume_full_early_refusal"] = combined3[-800:]

        # ------------------------------------------------------------ 4 continuation to four campaigns
        run_script("04_continuation", ROOT / "scripts" / "start_continuation.sh",
                   ["test-job-23-cont"], expect_rc=0)
        all_attempts = attempt_dirs()
        latest = latest_terminals()
        latest_status = {}
        for (cid, arm), adir in latest.items():
            latest_status[f"{cid}:{arm}"] = read_json(adir / "terminal.json").get("status")
        expected_latest = {
            f"{first_start['campaign_id']}:{first_start['arm_order'][0]}": "COMPLETE",
            f"{first_start['campaign_id']}:{first_start['arm_order'][1]}": "COMPLETE",
            f"{second_start['campaign_id']}:{second_start['arm_order'][0]}": "COMPLETE",
            f"{second_start['campaign_id']}:{second_start['arm_order'][1]}": "COMPLETE",
        }
        br4 = read_json(ROOT / "batch-output" / "batch_result.json")
        check("continuation_four_campaigns",
              br4.get("status") == "COMPLETE" and br4.get("campaigns_total") == 4
              and br4.get("campaigns_completed") == 4 and br4.get("attempts_run") == 2
              and latest_status == expected_latest
              and len({p.split("/attempt-")[0] for p in
                       (p.relative_to(ROOT / "batch-output" / "attempts").as_posix() for p in all_attempts)}) == 4,
              {"batch_result": {k: br4.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")},
               "latest_status": latest_status})
        cont_receipts = sorted((ROOT / "start-checks").glob("continuation-test-job-23-cont-*.json"))
        check("continuation_start_check_receipt",
              len(cont_receipts) == 1 and read_json(cont_receipts[0]).get("pass") is True,
              [str(p) for p in cont_receipts])
        check("observed_restored_after_continuation", sha(observed_path) == at_rest_sha, sha(observed_path))
        ph_cont = pair_hours_receipt("continuation", "test-job-23-cont")
        check("continuation_pair_hours_before_includes_earlier_jobs",
              ph_cont is not None
              and ph_cont.get("pair_hours_before", 0) > ph_first.get("pair_hours_before", 0)
              and any(item.get("kind") == "release" for item in ph_cont.get("lease_records", [])),
              {"first": ph_first.get("pair_hours_before") if ph_first else None,
               "continuation": ph_cont.get("pair_hours_before") if ph_cont else None,
               "lease_records": ph_cont.get("lease_records") if ph_cont else None})
        br4_ph = br4.get("pair_hours_before")
        check("batch_result_records_pair_hours_before",
              (br4_ph is None and "pair_hours_before" not in br4)
              or abs(float(br4_ph) - float(ph_cont.get("pair_hours_before"))) < 1e-6,
              {"batch_result_pair_hours_before": br4_ph,
               "receipt_pair_hours_before": ph_cont.get("pair_hours_before") if ph_cont else None})
        # pins and pinned tools unchanged through all runs
        check("pins_and_wrappers_unchanged",
              sha(pins_first_path) == pins_first_sha and sha(pins_full_path) == pins_full_sha
              and sha(ROOT / "launch_wrapper.py") == "d48c928153d417b78bcc02537d2238a6364d4d5cdc574e3cd4b3c49bb2659e1b"
              and sha(ROOT / "lease_runner.py") == sha(STAGE / "lease_runner.py"),
              {})

        # ------------------------------------------------------------ 4b Local-21: used root needs pair_hours_before
        before_batch_dirs = {p.relative_to(ROOT).as_posix() for p in attempt_dirs()}
        before_batch_result_sha = sha(ROOT / "batch-output" / "batch_result.json")
        used_cmd = [PY, "-B", str(ROOT / "launch_wrapper.py"), "batch",
                    "--roster", str(roster_path), "--pins", str(pins_full_path),
                    "--out", str(ROOT / "batch-output"), "--job-id", "test-job-23-used-no-ph"]
        log(f"RUN 04b_used_root_no_pair_hours: {used_cmd}")
        used_proc = subprocess.run(used_cmd, env=base_env(), capture_output=True, text=True, timeout=120)
        (OUT / "04b_used_root_no_pair_hours.out").write_text(used_proc.stdout)
        (OUT / "04b_used_root_no_pair_hours.err").write_text(used_proc.stderr)
        write_json(OUT / "04b_used_root_no_pair_hours.rc.json",
                   {"cmd": used_cmd, "rc": used_proc.returncode})
        combined_used = used_proc.stdout + used_proc.stderr
        check("used_root_without_pair_hours_before_refused",
              used_proc.returncode == 2
              and "pair_hours_before is required" in combined_used
              and {p.relative_to(ROOT).as_posix() for p in attempt_dirs()} == before_batch_dirs
              and sha(ROOT / "batch-output" / "batch_result.json") == before_batch_result_sha,
              {"rc": used_proc.returncode, "stdout_tail": used_proc.stdout[-500:],
               "stderr_tail": used_proc.stderr[-500:]})

        # ------------------------------------------------------------ 4c limit hit halts batch; ack does not release
        limit_out = ROOT / "limit-batch"
        limit_env = base_env()
        limit_env.update({
            "A4_TEST_LIMIT_HIT_CAMPAIGN": first_start["campaign_id"],
            "A4_TEST_LIMIT_HIT_ARM": first_start["arm_order"][0],
            "A4_TEST_LIMIT_HIT_ATTEMPT": "1",
            "A4_TEST_LIMIT_SECONDS": "0.3",
        })
        limit_cmd = [PY, "-B", str(ROOT / "lease_runner.py"),
                     "--pins", str(pins_full_path), "--observed", str(ROOT / "observed.json"),
                     "--lock-dir", str(ROOT / "r1_locks"), "--record-dir", str(ROOT / "lease-records"),
                     "--job-id", "test-job-23-limit-hit", "--",
                     PY, "-B", str(ROOT / "launch_wrapper.py"), "batch",
                     "--roster", str(roster_path), "--pins", str(pins_full_path),
                     "--out", str(limit_out), "--job-id", "test-job-23-limit-hit"]
        log(f"RUN 04c_limit_hit: {limit_cmd}")
        limit_proc = subprocess.run(limit_cmd, env=limit_env, capture_output=True, text=True, timeout=120)
        (OUT / "04c_limit_hit.out").write_text(limit_proc.stdout)
        (OUT / "04c_limit_hit.err").write_text(limit_proc.stderr)
        write_json(OUT / "04c_limit_hit.rc.json", {"cmd": limit_cmd, "rc": limit_proc.returncode})
        try:
            limit_result = json.loads(limit_proc.stdout)
        except Exception:
            limit_result = None
        limit_target = (limit_out / "attempts" / first_start["campaign_id"]
                        / first_start["arm_order"][0] / "attempt-01" / "terminal.json")
        limit_terminal = read_json(limit_target) if limit_target.is_file() else None
        limit_attempts = []
        if (limit_out / "attempts").is_dir():
            limit_attempts = sorted(
                p.relative_to(limit_out).as_posix()
                for p in (limit_out / "attempts").glob("*/*/attempt-*") if p.is_dir())
        expected_limit_attempt = f"attempts/{first_start['campaign_id']}/{first_start['arm_order'][0]}/attempt-01"
        check("limit_hit_halts_batch",
              limit_proc.returncode == 2 and limit_result is not None
              and limit_result.get("status") == "SCIENCE_STOP"
              and "limit_hit" in str(limit_result.get("stop_reason"))
              and limit_result.get("campaigns_completed") == 0
              and limit_result.get("attempts_run") == 1
              and limit_terminal is not None
              and limit_terminal.get("status") in ("STOP", "INFRASTRUCTURE_STOP")
              and limit_terminal.get("stop_class") == "limit_hit"
              and limit_terminal.get("retry_allowed") is False
              and limit_attempts == [expected_limit_attempt],
              {"rc": limit_proc.returncode, "result": limit_result,
               "terminal": limit_terminal, "attempts": limit_attempts,
               "stderr_tail": limit_proc.stderr[-400:]})
        limit_digest = sha(limit_target) if limit_target.is_file() else None
        ack_cmd = [PY, "-B", str(ROOT / "lease_runner.py"),
                   "--pins", str(pins_full_path), "--observed", str(ROOT / "observed.json"),
                   "--lock-dir", str(ROOT / "r1_locks"), "--record-dir", str(ROOT / "lease-records"),
                   "--job-id", "test-job-23-limit-hit-ack", "--",
                   PY, "-B", str(ROOT / "launch_wrapper.py"), "batch",
                   "--roster", str(roster_path), "--pins", str(pins_full_path),
                   "--out", str(limit_out), "--job-id", "test-job-23-limit-hit-ack",
                   "--acknowledge-stop", str(limit_digest), "--pair-hours-before", "0.0"]
        log(f"RUN 04d_limit_hit_ack: {ack_cmd}")
        ack_proc = subprocess.run(ack_cmd, env=base_env(), capture_output=True, text=True, timeout=120)
        (OUT / "04d_limit_hit_ack.out").write_text(ack_proc.stdout)
        (OUT / "04d_limit_hit_ack.err").write_text(ack_proc.stderr)
        write_json(OUT / "04d_limit_hit_ack.rc.json", {"cmd": ack_cmd, "rc": ack_proc.returncode})
        try:
            ack_result = json.loads(ack_proc.stdout)
        except Exception:
            ack_result = None
        ack_attempts = []
        if (limit_out / "attempts").is_dir():
            ack_attempts = sorted(
                p.relative_to(limit_out).as_posix()
                for p in (limit_out / "attempts").glob("*/*/attempt-*") if p.is_dir())
        check("limit_hit_ack_does_not_release",
              ack_proc.returncode == 2 and ack_result is not None
              and ack_result.get("status") == "SCIENCE_STOP"
              and "limit_hit" in str(ack_result.get("stop_reason"))
              and ack_result.get("attempts_run") == 0
              and ack_result.get("acknowledged_stops") == []
              and ack_attempts == limit_attempts
              and not (limit_out / "acknowledged_stops").exists(),
              {"rc": ack_proc.returncode, "result": ack_result,
               "attempts": ack_attempts, "stderr_tail": ack_proc.stderr[-400:]})
        RESULT["limit_hit"] = {
            "terminal_sha256": limit_digest,
            "terminal_status": (limit_terminal or {}).get("status"),
            "stop_class": (limit_terminal or {}).get("stop_class"),
            "batch_status": (limit_result or {}).get("status"),
            "ack_batch_status": (ack_result or {}).get("status"),
        }

        # ------------------------------------------------------------ 5 audit prep: forecast-digests publication
        fd_job = "test-job-23-fd-01"
        fd_env = base_env()
        fd_cmd = [PY, "-B", str(ROOT / "lease_runner.py"),
                  "--pins", str(ROOT / "pins-full.json"), "--observed", str(ROOT / "observed.json"),
                  "--lock-dir", str(ROOT / "r1_locks"), "--record-dir", str(ROOT / "lease-records"),
                  "--job-id", fd_job, "--",
                  PY, "-B", str(ROOT / "launch_wrapper.py"), "job", "forecast-digests", fd_job,
                  "--out", str(ROOT / "forecast-digests.json")]
        log(f"RUN forecast_digests: {fd_cmd}")
        fd_proc = subprocess.run(fd_cmd, env=fd_env, capture_output=True, text=True, timeout=600)
        (OUT / "05a_forecast_digests.out").write_text(fd_proc.stdout)
        (OUT / "05a_forecast_digests.err").write_text(fd_proc.stderr)
        write_json(OUT / "05a_forecast_digests.rc.json", {"cmd": fd_cmd, "rc": fd_proc.returncode})
        check("forecast_digests_returncode", fd_proc.returncode == 0,
              {"rc": fd_proc.returncode, "stderr_tail": fd_proc.stderr[-600:], "stdout_tail": fd_proc.stdout[-400:]})
        fd_path = ROOT / "forecast-digests.json"
        fd_doc = read_json(fd_path) if fd_path.is_file() else None
        check("forecast_digests_file_metadata_only",
              fd_doc is not None and fd_doc.get("schema") == "paperb_a4_forecast_digests/v1"
              and fd_doc.get("entry_count") == len(fd_doc.get("entries", [])) and fd_doc.get("entry_count") == 5
              and all(set(e.keys()) == {"campaign_id", "arm", "attempt", "ledger_path", "ledger_bytes", "ledger_sha256"}
                      for e in fd_doc.get("entries", []))
              and "records_written" not in fd_path.read_text()
              and '"y_raw"' not in fd_path.read_text(),
              {"entry_count": fd_doc.get("entry_count") if fd_doc else None})
        check("observed_restored_after_forecast_digests", sha(observed_path) == at_rest_sha, sha(observed_path))

        # publish forecast-digests.json in a local fixture 'origin/coord/coordinator'
        publication_bare = BASE / "publication.git"
        publication_repo = BASE / "publication-repo"
        subprocess.run(["git", "init", "--bare", "-q", str(publication_bare)], check=True)
        subprocess.run(["git", "init", "-q", str(publication_repo)], check=True)
        subprocess.run(["git", "-C", str(publication_repo), "config", "user.email", "test@example.com"], check=True)
        subprocess.run(["git", "-C", str(publication_repo), "config", "user.name", "test"], check=True)
        pub_rel = "reports/20261216-4a-pilot-stage-v3/forecast-digests.json"
        pub_dest = publication_repo / pub_rel
        pub_dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(fd_path, pub_dest)
        subprocess.run(["git", "-C", str(publication_repo), "add", pub_rel], check=True)
        subprocess.run(["git", "-C", str(publication_repo), "commit", "-q", "-m", "publish forecast digests"], check=True)
        subprocess.run(["git", "-C", str(publication_repo), "branch", "-M", "coordinator"], check=True)
        subprocess.run(["git", "-C", str(publication_repo), "push", "-q", str(publication_bare),
                        "coordinator:refs/heads/coord/coordinator"], check=True)
        PUB_COMMIT = subprocess.check_output(
            ["git", "-C", str(publication_repo), "rev-parse", "HEAD"], text=True).strip()
        subprocess.run(["git", "-C", str(ROOT / "src"), "remote", "set-url", "origin", str(publication_bare)], check=True)
        subprocess.run(["git", "-C", str(ROOT / "src"), "update-ref", "-d",
                        "refs/remotes/origin/coord/coordinator"], check=False)
        subprocess.run(["git", "-C", str(ROOT / "src"), "fetch", "-q", "origin",
                        "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"], check=True)
        TEST_SRC_CLEAN = subprocess.check_output(
            ["git", "-C", str(ROOT / "src"), "status", "--porcelain", "--untracked-files=all"], text=True).strip()
        check("publication_commit_prepared",
              len(PUB_COMMIT) == 40 and TEST_SRC_CLEAN == "",
              {"pub_commit": PUB_COMMIT, "pub_path": pub_rel, "test_src_clean": TEST_SRC_CLEAN == ""})
        RESULT["forecast_digests_publication"] = {
            "commit": PUB_COMMIT, "path": pub_rel, "file_sha256": sha(fd_path),
        }
        # local-only commit with the same published tree must be refused
        local_only_tree = subprocess.check_output(
            ["git", "-C", str(ROOT / "src"), "rev-parse", f"{PUB_COMMIT}^{{tree}}"], text=True).strip()
        local_only = subprocess.check_output(
            ["git", "-C", str(ROOT / "src"), "-c", "user.email=test@example.com", "-c", "user.name=test",
             "commit-tree", local_only_tree, "-p", PUB_COMMIT, "-m", "local only"], text=True,
            input="local only\n").strip()
        p_local = run_script("05b_audit_local_commit_refused", ROOT / "scripts" / "run_audit.sh",
                             ["test-job-23-audit-local", "--forecast-digests-commit", f"{local_only}:{pub_rel}"],
                             expect_rc=1)
        check("audit_local_only_commit_refused",
              "not contained in origin/coord/coordinator" in (p_local.stdout + p_local.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-local").exists(),
              {"local_commit": local_only, "stderr_tail": (p_local.stdout + p_local.stderr)[-500:]})

        # ------------------------------------------------------------ 6 audit admission, limit hit, interrupted repeat
        def set_audit_limits(audit_fits, audit_cpu_hours=None):
            doc = read_json(pins_full_path)
            doc["limits"]["audit_fits"] = audit_fits
            if audit_cpu_hours is not None:
                doc["limits"]["audit_cpu_hours"] = audit_cpu_hours
            write_json(pins_full_path, doc)
            return sha(pins_full_path)

        # Local-21: initial audit below the full plan is refused before any output.
        pins_full_limit5_sha = set_audit_limits(5)
        p5 = run_script("06a_audit_initial_refused", ROOT / "scripts" / "run_audit.sh",
                        ["test-job-23-audit-initial-refused", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}"],
                        expect_rc=1)
        check("audit_initial_below_plan_refused",
              "remaining fits 5 below required 60" in (p5.stdout + p5.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-initial-refused").exists(),
              {"stderr_tail": (p5.stdout + p5.stderr)[-600:]})
        # An initial plan exactly at the remaining fits is admitted and uses every fit.
        pins_full_limit60_sha = set_audit_limits(60, 4.3)
        p5b = run_script("06b_audit_initial_exact_complete", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-exact", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}"],
                         expect_rc=0)
        exact_dir = ROOT / "audit" / "test-job-23-audit-exact"
        exact_records_path = exact_dir / "out" / "audit_records.json"
        exact_doc = read_json(exact_records_path) if exact_records_path.is_file() else None
        exact_state = read_json(exact_dir / "out" / "audit_fits_state.json") if (exact_dir / "out" / "audit_fits_state.json").is_file() else None
        check("audit_initial_exact_plan_complete",
              exact_doc is not None and exact_doc.get("status") == "COMPLETE"
              and exact_doc.get("audit_fits", {}).get("used") == 60
              and exact_doc.get("audit_fits", {}).get("started_this_run") == 60
              and exact_doc.get("audit_fits", {}).get("planned") == 60
              and exact_doc.get("audit_fits", {}).get("limit") == 60
              and exact_doc.get("audit_fits", {}).get("stop") is False
              and exact_doc.get("audit_fits", {}).get("admission", {}).get("kind") == "initial"
              and exact_state == {"schema": "paperb_a4_audit_fits_state/v1", "fits_started": 60, "fits_limit": 60},
              {"status": exact_doc.get("status") if exact_doc else None,
               "audit_fits": exact_doc.get("audit_fits") if exact_doc else None,
               "state": exact_state})
        check("observed_restored_after_audit_exact", sha(observed_path) == at_rest_sha, sha(observed_path))
        # An initial audit interrupted by the CPU bound after one fit leaves state and records.
        pins_full_cpu_stop_sha = set_audit_limits(60, 600.0 / 3600.0)
        p6i = run_script("06c_audit_interrupted_cpu_budget", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-interrupted", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}"],
                         expect_rc=2, env_extra={"A4_TEST_AUDIT_BURN_FIRST": "1"})
        limit_dir = ROOT / "audit" / "test-job-23-audit-interrupted"
        limit_records_path = limit_dir / "out" / "audit_records.json"
        limit_doc = read_json(limit_records_path) if limit_records_path.is_file() else None
        limit_state = read_json(limit_dir / "out" / "audit_fits_state.json") if (limit_dir / "out" / "audit_fits_state.json").is_file() else None
        limit_receipt = read_json(limit_dir / "audit-cpu-resume-receipt.json") if (limit_dir / "audit-cpu-resume-receipt.json").is_file() else None
        limit_used_seconds = (limit_doc or {}).get("audit_cpu", {}).get("used_child_cpu_seconds")
        check("audit_interrupted_records_and_state",
              limit_doc is not None and limit_doc.get("status") == "BUDGET_STOP"
              and limit_doc.get("audit_fits", {}).get("used") == 1
              and limit_doc.get("audit_fits", {}).get("started_this_run") == 1
              and limit_doc.get("audit_fits", {}).get("planned") == 60
              and limit_doc.get("audit_fits", {}).get("limit") == 60
              and limit_doc.get("audit_fits", {}).get("stop") is False
              and limit_doc.get("audit_cpu", {}).get("stop") is True
              and isinstance(limit_used_seconds, (int, float)) and limit_used_seconds > 0
              and limit_state == {"schema": "paperb_a4_audit_fits_state/v1", "fits_started": 1, "fits_limit": 60}
              and limit_receipt is not None and limit_receipt.get("admission", {}).get("kind") == "initial",
              {"status": limit_doc.get("status") if limit_doc else None,
               "audit_fits": limit_doc.get("audit_fits") if limit_doc else None,
               "audit_cpu": limit_doc.get("audit_cpu") if limit_doc else None,
               "state": limit_state, "stderr_tail": (p6i.stdout + p6i.stderr)[-400:]})
        check("observed_restored_after_audit_interrupt", sha(observed_path) == at_rest_sha, sha(observed_path))
        # A repeat refused because remaining fits (60 - 1 = 59) are below the 60-fit plan.
        pins_full_repeat_fits_refused_sha = set_audit_limits(60, 4.3)
        p6 = run_script("06d_audit_repeat_fits_refused", ROOT / "scripts" / "run_audit.sh",
                        ["test-job-23-audit-repeat-refused", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                         "--prior-audit-dir", str(limit_dir), "--repeat-cpu-seconds-bound", "60"],
                        expect_rc=1)
        check("audit_repeat_refused_remaining_fits",
              "remaining fits 59 below required 60" in (p6.stdout + p6.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-repeat-refused").exists(),
              {"stderr_tail": (p6.stdout + p6.stderr)[-600:]})
        # Interrupted audit with state file only (no audit_records) must fail closed.
        state_only = ROOT / "audit" / "test-job-23-audit-state-only"
        (state_only / "out").mkdir(parents=True, exist_ok=True)
        shutil.copy2(limit_dir / "out" / "audit_fits_state.json", state_only / "out" / "audit_fits_state.json")
        p6s = run_script("06e_audit_repeat_state_only_refused", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-state", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(state_only), "--repeat-cpu-seconds-bound", "60"],
                         expect_rc=1)
        check("audit_repeat_state_only_refused",
              "interrupted fits" in (p6s.stdout + p6s.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-repeat-state").exists(),
              {"stderr_tail": (p6s.stdout + p6s.stderr)[-600:]})
        # A repeat admitted because remaining fits (61 - 1 = 60) cover the full plan and CPU bound.
        pins_full_repeat_admitted_sha = set_audit_limits(61, 4.3)
        p7a = run_script("06f_audit_repeat_admitted", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-admitted", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(limit_dir), "--repeat-cpu-seconds-bound", "1"],
                         expect_rc=0)
        computed_bound = 60 * float(limit_used_seconds) / 1.0
        admitted_dir = ROOT / "audit" / "test-job-23-audit-repeat-admitted"
        audit_records_path = admitted_dir / "out" / "audit_records.json"
        audit_doc = read_json(audit_records_path) if audit_records_path.is_file() else None
        audit_receipt = read_json(admitted_dir / "audit-cpu-resume-receipt.json") if (admitted_dir / "audit-cpu-resume-receipt.json").is_file() else None
        check("audit_records_complete_after_interrupted_repeat",
              audit_doc is not None and audit_doc.get("status") == "COMPLETE"
              and len(audit_doc.get("campaigns", [])) == 4
              and all(c.get("status") == "COMPLETE" for c in audit_doc.get("campaigns", []))
              and len(audit_doc.get("starts", [])) == 2
              and audit_doc.get("audit_fits", {}).get("prior_started") == 1
              and audit_doc.get("audit_fits", {}).get("started_this_run") == 60
              and audit_doc.get("audit_fits", {}).get("used") == 61
              and audit_doc.get("audit_fits", {}).get("limit") == 61
              and audit_doc.get("audit_fits", {}).get("admission", {}).get("kind") == "interrupted_repeat"
              and audit_receipt is not None and audit_receipt.get("audit_fits_used_prior") == 1
              and audit_receipt.get("audit_fits_limit") == 61
              and abs(float(audit_receipt.get("repeat_cpu_seconds_bound", 0)) - computed_bound) < 1e-6
              and audit_receipt.get("repeat_cpu_seconds_bound_given") == 1.0
              and abs(float(audit_receipt.get("repeat_cpu_seconds_bound_computed", 0)) - computed_bound) < 1e-6
              and abs(float(audit_receipt.get("admission", {}).get("repeat_cpu_seconds_bound", 0)) - computed_bound) < 1e-6
              and audit_doc.get("audit_fits", {}).get("admission", {}).get("repeat_cpu_seconds_bound")
                  is not None
              and abs(float(audit_doc["audit_fits"]["admission"]["repeat_cpu_seconds_bound"]) - computed_bound) < 1e-6
              and audit_receipt.get("prior_audit_records_sha256") is not None,
              {"status": audit_doc.get("status") if audit_doc else None,
               "audit_fits": audit_doc.get("audit_fits") if audit_doc else None,
               "receipt": audit_receipt})
        check("observed_restored_after_audit_repeat", sha(observed_path) == at_rest_sha, sha(observed_path))
        # A repeat refused because the remaining CPU seconds do not cover the bound.
        pins_full_repeat_cpu_refused_sha = set_audit_limits(61, 4.3)
        p7b = run_script("06g_audit_repeat_cpu_refused", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-cpu", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(limit_dir), "--repeat-cpu-seconds-bound", "100000"],
                         expect_rc=1)
        check("audit_repeat_cpu_bound_refused",
              "remaining CPU seconds below the required bound" in (p7b.stdout + p7b.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-repeat-cpu").exists(),
              {"stderr_tail": (p7b.stdout + p7b.stderr)[-600:]})
        # With zero started fits the given bound is still required.
        zero_dir = ROOT / "audit" / "test-job-23-audit-zero-prior"
        (zero_dir / "out").mkdir(parents=True, exist_ok=True)
        zero_doc = copy.deepcopy(limit_doc)
        zero_doc["audit_fits"]["used"] = 0
        zero_doc["audit_fits"]["started_this_run"] = 0
        zero_doc["audit_cpu"]["used_child_cpu_seconds"] = 0.0
        write_json(zero_dir / "out" / "audit_records.json", zero_doc)
        p7z = run_script("06h_audit_repeat_zero_fits_bound_required", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-zero-bound", "--forecast-digests-commit",
                          f"{PUB_COMMIT}:{pub_rel}", "--prior-audit-dir", str(zero_dir)],
                         expect_rc=1)
        check("audit_repeat_zero_fits_requires_given_bound",
              "zero fits were started" in (p7z.stdout + p7z.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-repeat-zero-bound").exists(),
              {"stderr_tail": (p7z.stdout + p7z.stderr)[-600:]})
        RESULT["test_pins_scenarios"] = {
            "full_initial_sha256": pins_full_sha,
            "full_limit5_sha256": pins_full_limit5_sha,
            "full_limit60_sha256": pins_full_limit60_sha,
            "full_cpu_stop_sha256": pins_full_cpu_stop_sha,
            "full_repeat_fits_refused_sha256": pins_full_repeat_fits_refused_sha,
            "full_repeat_admitted_sha256": pins_full_repeat_admitted_sha,
            "full_repeat_cpu_refused_sha256": pins_full_repeat_cpu_refused_sha,
            "note": "test pins only; limits varied to exercise Local-21 initial refusal, exact-plan completion, CPU-budget interruption, and interrupted-repeat admission; real root pins remain ceiling 2240/40 (plan 1680/30)",
        }

        # ------------------------------------------------------------ 7 blinded summary
        summary_path = ROOT / "summary.json"
        p8 = run_script("07_summary", ROOT / "scripts" / "run_blinded_summary.sh",
                        ["test-job-23-summary-01", audit_records_path, summary_path], expect_rc=0)
        summary_doc = read_json(summary_path) if summary_path.is_file() else None
        check("summary_degenerate_or_no_n",
              summary_doc is not None and summary_doc.get("status") in ("DEGENERATE", "MISSING")
              and summary_doc.get("upper_planning_sd") is None and summary_doc.get("pooled_rms_sd") is None
              and "starts_total" not in summary_doc,
              {"status": summary_doc.get("status") if summary_doc else None,
               "upper_planning_sd": summary_doc.get("upper_planning_sd") if summary_doc else None,
               "keys": sorted(summary_doc.keys()) if summary_doc else None})
        RESULT["summary_status"] = summary_doc.get("status") if summary_doc else None

        # ------------------------------------------------------------ 7 publication list + content check
        pub_path = ROOT / "publication-list.json"
        p7 = run_script("07_publication_list", ROOT / "scripts" / "make_publication_list.sh",
                        ["test-job-23-pub-01", "--out", pub_path, "--summary", summary_path], expect_rc=0)
        pub = read_json(pub_path) if pub_path.is_file() else None
        entry_problems = []
        sealed_violations = []
        content_outcome_hits = []
        observed_entry_matches_lease_record = False
        allowed_entry_keys = {"path", "relative", "category", "bytes", "sha256"}
        if pub is not None:
            sealed_patterns = [
                re.compile(r"^batch-output/attempts/[^/]+/[^/]+/attempt-\d+/chunk(/|$)"),
                re.compile(r"^audit(/|$)"),
            ]
            # gather sealed outcome values from campaign ledgers and audit records
            outcome_values = set()
            for adir in attempt_dirs():
                for cfile in (adir / "chunk" / "campaigns").glob("*/*"):
                    for fname in ("ledger.jsonl", "runs.jsonl", "a4_ledger.jsonl"):
                        fpath = cfile / fname
                        if not fpath.is_file():
                            continue
                        for line in fpath.read_text().splitlines():
                            if not line.strip():
                                continue
                            try:
                                obj = json.loads(line)
                            except ValueError:
                                continue
                            stack = [obj]
                            while stack:
                                cur = stack.pop()
                                if isinstance(cur, dict):
                                    for k, v in cur.items():
                                        if k == "parsed_metrics" and isinstance(v, dict):
                                            for mv in v.values():
                                                if isinstance(mv, (int, float)) and not isinstance(mv, bool):
                                                    outcome_values.add(float(mv))
                                        elif k == "metric" and isinstance(v, (int, float)) and not isinstance(v, bool):
                                            outcome_values.add(float(v))
                                        else:
                                            stack.append(v)
                                elif isinstance(cur, list):
                                    stack.extend(cur)
            if audit_doc is not None:
                stack = [audit_doc]
                while stack:
                    cur = stack.pop()
                    if isinstance(cur, dict):
                        for k, v in cur.items():
                            if k in ("metric", "y_raw", "Y", "delta", "value") and isinstance(v, (int, float)) \
                                    and not isinstance(v, bool):
                                outcome_values.add(float(v))
                            elif isinstance(v, (dict, list)):
                                stack.append(v)
                    elif isinstance(cur, list):
                        stack.extend(cur)

            for idx, entry in enumerate(pub.get("entries", [])):
                if not isinstance(entry, dict) or not entry.get("path"):
                    entry_problems.append({"index": idx, "problem": "missing path", "entry": entry})
                    continue
                if set(entry.keys()) - allowed_entry_keys:
                    entry_problems.append({"index": idx, "problem": "unexpected entry keys",
                                           "keys": sorted(entry.keys())})
                p = Path(entry["path"])
                rel = str(entry.get("relative", ""))
                if not p.is_file():
                    entry_problems.append({"index": idx, "problem": "missing file", "path": str(p)})
                    continue
                if sha(p) != entry.get("sha256") or p.stat().st_size != entry.get("bytes"):
                    if rel == "observed.json":
                        # The publication-list job runs under lease_runner: observed.json holds
                        # the running lease record during the command and is restored at rest
                        # after release.  Match the immutable lease-running copy for that job.
                        running = [q for q in (ROOT / "lease-records").glob(
                            "lease-running-test-job-23-pub-01-*.json")
                            if sha(q) == entry.get("sha256") and q.stat().st_size == entry.get("bytes")]
                        if running:
                            observed_entry_matches_lease_record = True
                        else:
                            entry_problems.append({"index": idx, "problem": "digest/size mismatch",
                                                   "path": str(p)})
                    else:
                        entry_problems.append({"index": idx, "problem": "digest/size mismatch", "path": str(p)})
                if any(pat.search(rel) for pat in sealed_patterns):
                    sealed_violations.append({"index": idx, "relative": rel})
                # content scan: parse JSON/JSONL and search numeric outcome values and outcome keys
                raw = p.read_bytes()
                text = raw.decode("utf-8", errors="replace")
                for key in ("parsed_metrics", "\"y_raw\"", "\"terminal_gain\"", "\"outcomes\""):
                    if key in text:
                        content_outcome_hits.append({"relative": rel, "match": key})
                # exact numeric comparison on parsed JSON/JSONL
                parsed_objs = []
                try:
                    parsed_objs.append(json.loads(text))
                except Exception:
                    for line in text.splitlines():
                        if not line.strip():
                            continue
                        try:
                            parsed_objs.append(json.loads(line))
                        except Exception:
                            continue

                def scan_value(cur):
                    if isinstance(cur, dict):
                        for k, v in cur.items():
                            if k == "metric" and isinstance(v, (int, float)) and not isinstance(v, bool):
                                content_outcome_hits.append({"relative": rel, "match": f"key metric={v}"})
                            elif k in ("parsed_metrics", "y_raw", "terminal_gain"):
                                content_outcome_hits.append({"relative": rel, "match": f"key {k}"})
                            elif isinstance(v, (dict, list)):
                                scan_value(v)
                    elif isinstance(cur, list):
                        for v in cur:
                            scan_value(v)
                    elif isinstance(cur, (int, float)) and not isinstance(cur, bool):
                        fv = float(cur)
                        for ov in outcome_values:
                            if fv == ov:
                                content_outcome_hits.append({"relative": rel,
                                                             "match": f"sealed outcome value {ov}"})
                                break

                for obj in parsed_objs:
                    scan_value(obj)
                # raw text search for outcome values not parsed as JSON
                for ov in outcome_values:
                    for token in {repr(ov), str(ov), f"{ov:.6f}"}:
                        if len(token) >= 5 and token in text:
                            content_outcome_hits.append({"relative": rel, "match": f"text {token}"})
                            break
            pub_raw = pub_path.read_text()
            embedded_terminal_keys = [k for k in ("records_written", "\"spending\"", "\"exposure\"")
                                      if k in pub_raw]
            check("publication_entries_digest_metadata_only",
                  not entry_problems and pub.get("entry_count") == len(pub.get("entries", []))
                  and observed_entry_matches_lease_record,
                  {"entry_problems": entry_problems[:10], "entry_count": pub.get("entry_count"),
                   "observed_entry_matches_lease_record": observed_entry_matches_lease_record})
            check("publication_no_sealed_files", not sealed_violations,
                  sealed_violations[:10])
            check("publication_no_outcome_value_by_content", not content_outcome_hits,
                  {"outcome_values_checked": len(outcome_values),
                   "hits": content_outcome_hits[:20]})
            check("publication_terminal_records_digests_only",
                  not embedded_terminal_keys and any(
                      e.get("relative", "").endswith("/terminal.json") for e in pub.get("entries", []))
                  and all(set(e.keys()) <= allowed_entry_keys for e in pub.get("entries", [])),
                  {"embedded_terminal_keys": embedded_terminal_keys})
            RESULT["publication_check"] = {
                "entries": pub.get("entry_count"),
                "outcome_values_checked": len(outcome_values),
                "sealed_violations": len(sealed_violations),
                "content_hits": len(content_outcome_hits),
                "entry_problems": len(entry_problems),
                "observed_entry_matches_lease_record": observed_entry_matches_lease_record,
            }
        else:
            check("publication_file_exists", False, str(pub_path))

        # stop the services and close their start records through the stop script
        run_script("08_stop_services_main", ROOT / "scripts" / "stop_services.sh", [], expect_rc=0)
        stop_files = sorted(service_dir.glob("service-stop-*.json"))
        stop_services = {read_json(q).get("service") for q in stop_files}
        check("stop_services_records_written",
              {"proposer", "sidecar"} <= stop_services and len(stop_files) >= 4,
              {"stop_files": len(stop_files), "services": sorted(stop_services)})

        # ------------------------------------------------------------ 8 safety checks
        check("no_writes_under_real_root",
              not (REAL_ROOT / "batch-output").exists() and not (REAL_ROOT / "audit").exists()
              and not (REAL_ROOT / "start-checks").exists() and not (REAL_ROOT / "lease-records").exists()
              and not (REAL_ROOT / "forecast-digests.json").exists()
              and not (REAL_ROOT / "summary.json").exists()
              and not (REAL_ROOT / "publication-list.json").exists(),
              {"real_root_entries": sorted(p.name for p in REAL_ROOT.iterdir())})
        check("no_real_roster_seed_used",
              all(not (11_000_001 <= s["start_seed"] <= 11_000_056) for s in roster["starts"])
              and all(not (11_200_001 <= a <= 11_200_560) for s in roster["starts"] for a in s["audit_seeds"]),
              roster["start_block"])
    finally:
        try:
            if (ROOT / "scripts" / "stop_services.sh").is_file():
                subprocess.run(["bash", str(ROOT / "scripts" / "stop_services.sh")],
                               env=base_env(), capture_output=True, text=True, timeout=60)
        except Exception:
            pass
        # verify no fake listeners remain
        subs = []
        for name in ("fake_server", "stub_sidecar"):
            r = subprocess.run(["pgrep", "-af", str(BASE / name)], capture_output=True, text=True)
            for line in (r.stdout or "").splitlines():
                if line.strip() and str(os.getpid()) not in line:
                    subs.append(line)
        RESULT["cleanup"] = {"remaining_matching_processes": subs}
        RESULT["finished_utc"] = utc()
        RESULT["ok"] = not RESULT["failures"]
        write_json(BASE / "result.json", RESULT)
        log(f"RESULT ok={RESULT['ok']} failures={RESULT['failures']}")
    return 0 if RESULT.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())
