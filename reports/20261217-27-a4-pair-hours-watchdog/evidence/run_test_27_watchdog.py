#!/home/dwong/anaconda3/bin/python3
"""Focused watchdog tests for compute/20261217-27 (tier 2, throwaway /tmp roots).

Fake nvidia-smi, scripted manager/worker, stub sidecar only.  No GPU, real
model, service, roster seed, real-root write or sealed data access.
"""
from __future__ import annotations

import copy
import hashlib
import json
import os
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

REAL_ROOT = Path("/work/dwong/pbc-20261216-19-a4")
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PY = "/home/dwong/anaconda3/bin/python3"
BASE = Path(sys.argv[1]).resolve()
STAGE = Path(sys.argv[2]).resolve()
RESULT = {"task": "compute/20261217-27", "mode": "watchdog_focused_tmp_run",
          "host": socket.gethostname(), "base": str(BASE),
          "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
          "checks": {}, "failures": []}
BASE.mkdir(parents=True, exist_ok=True)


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


def check(name, cond, detail=None):
    RESULT["checks"][name] = {"ok": bool(cond), "detail": detail}
    if not cond:
        RESULT["failures"].append(name)
        log(f"CHECK FAIL {name}: {detail}")
    else:
        log(f"CHECK PASS {name}")
    return bool(cond)


def proc_stat(pid):
    try:
        stat = Path(f"/proc/{pid}/stat").read_text()
        rest = stat[stat.rindex(")") + 2:].split()
        return rest[0], int(rest[19])
    except Exception:
        return None, None


def proc_alive(pid, ticks=None):
    state, actual = proc_stat(pid)
    if state is None or state in ("Z", "X"):
        return False
    if ticks is not None and actual != ticks:
        return False
    return True


def root_processes(root: Path):
    found = []
    needle = str(root).encode()
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit() or int(entry.name) == os.getpid():
            continue
        try:
            cmd = (entry / "cmdline").read_bytes()
        except Exception:
            continue
        if needle in cmd:
            found.append(int(entry.name))
    return sorted(found)


def wait_until(pred, timeout, interval=0.05):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if pred():
            return True
        time.sleep(interval)
    return pred()


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def used_hours(root: Path):
    code = ("import sys; sys.path.insert(0, %r); import a4_job as A; "
            "print(A._used_pair_hours())" % str(root))
    out = subprocess.check_output([PY, "-B", "-c", code], text=True).strip()
    return float(out)


def start_records(root: Path):
    out = {}
    for path in sorted((root / "service-records").glob("service-start-*.json")):
        doc = read_json(path)
        out.setdefault(doc.get("service"), []).append((path, doc))
    return out


def stop_records(root: Path):
    out = {}
    for path in sorted((root / "service-records").glob("service-stop-*.json")):
        doc = read_json(path)
        out.setdefault(doc.get("service"), []).append((path, doc))
    return out


def records_closed(root: Path):
    st, sp = start_records(root), stop_records(root)
    return all(len(sp.get(k, [])) >= len(v) for k, v in st.items())


def build_case(name, *, allowed_seconds, margin_seconds, grace_seconds,
               proposer_sleeper=False, hang_target=None):
    case = BASE / name
    if case.exists():
        raise SystemExit(f"refusing existing case dir {case}")
    case.mkdir(parents=True)
    root = case / "root"
    subprocess.run(["cp", "-a", str(REAL_ROOT), str(root)], check=True)
    shutil.copy2(STAGE / "a4_job.py", root / "a4_job.py")
    (root / "a4_job.py").chmod(0o755)
    for sname in ("start_services.sh", "stop_services.sh", "pair_hours_watchdog.py"):
        src = STAGE / "scripts" / sname
        shutil.copy2(src, root / "scripts" / sname)
        (root / "scripts" / sname).chmod(0o755)
    for script in sorted((root / "scripts").glob("*.sh")):
        txt = script.read_text()
        if str(REAL_ROOT) in txt:
            script.write_text(txt.replace(str(REAL_ROOT), str(root)))
        script.chmod(0o755)
    deploy = case / "deploy"
    deploy.mkdir()
    shutil.copy2(STAGE / "deploy" / "stub_sidecar.py", deploy / "stub_sidecar.py")
    (deploy / "stub_sidecar.py").chmod(0o755)
    shim = deploy / "shim"
    shim.mkdir()
    shutil.copy2(STAGE / "deploy" / "sitecustomize.py", shim / "sitecustomize.py")
    fakebin = case / "fakebin"
    fakebin.mkdir()
    shutil.copy2(STAGE / "deploy" / "nvidia_smi.py", fakebin / "nvidia-smi")
    (fakebin / "nvidia-smi").chmod(0o755)
    fake_model = case / "fake_model.gguf"
    fake_model.write_bytes(b"test model bytes for compute/20261217-27; not a model\n")
    fake_server = case / "fake_server"
    subprocess.run(["gcc", "-O2", "-o", str(fake_server),
                    str(STAGE / "deploy" / "fake_server.c")], check=True)
    fake_server.chmod(0o755)
    prop_port = free_port()
    side_port = free_port()
    while side_port == prop_port:
        side_port = free_port()
    prop_health = f"http://127.0.0.1:{prop_port}/health"
    sidecar_health_url = f"http://127.0.0.1:{side_port}/health"
    sys.path.insert(0, str(HARNESS / "src"))
    sys.path.insert(0, str(root / "src"))
    sys.path.insert(0, str(PYDEPS))
    os.environ["AR_HARNESS_ROOT"] = str(HARNESS)
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    from r1.c3 import a4_seed_roster as RS
    from r1.c3 import live_ablation as LA
    from r1.c3.serve import Pin, write_fake_pin

    roster = RS.build_roster(start_base=13_000_001, audit_base=13_200_001,
                             confirmation_block=(13_100_001, 13_100_427), seed=20261222)
    RS.check_roster(roster)
    roster_path = root / "roster.json"
    write_json(roster_path, roster)
    features = list(LA.X_BASE_FEATURES) + list(LA.X_MISSING_INDICATORS) + ["mode_is_second"]
    base_features = list(LA.X_BASE_FEATURES)
    y = [1.0 / 12.0] * 12
    x_payload = {
        "schema": LA.X_MODEL_SCHEMA, "mode": "reduced", "reason": "watchdog temp test",
        "features": features, "base_features": base_features,
        "modes": ["append_only_summary", "none"], "second_mode": "none",
        "k_neighbors": 20, "shrinkage": 10,
        "tasks": {"digits_mlp": {"means": [0.0] * len(base_features),
                                 "sds": [1.0] * len(base_features),
                                 "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y}},
    }
    x_model = root / "x_model.json"
    x_model.write_bytes(json.dumps(x_payload, sort_keys=True, separators=(",", ":")).encode() + b"\n")
    observed_path = root / "observed.json"
    write_json(observed_path, {
        "model": "NVIDIA L40S", "proposer_model": "gemma4_31b", "memory_check": "pass",
        "lease": False, "gpu_uuid": "GPU-TEST-PROPOSER", "driver": "570.211.01",
        "memory_total": 46068, "memory_free": 31000, "other_processes_start": 0,
        "other_processes_end": 0, "request": "watchdog temp test", "scope": "tier-2 temp test",
        "environment_freeze": "fake", "host_class": "deepthought",
        "lease_path": str(root / "r1_locks" / "GPU-TEST-PROPOSER.lock"),
        "chunk_start_utc": "2026-12-16T00:00:00Z",
    })
    at_rest_sha = sha(observed_path)
    full_ids = [f"{s['campaign_id']}:{arm}" for s in roster["starts"][:2] for arm in s["arm_order"]]
    first_ids = full_ids[:2]
    base_pins = read_json(REAL_ROOT / "pins-full.json")
    code_commit = subprocess.check_output(
        ["git", "-C", str(root / "src"), "rev-parse", "HEAD"], text=True).strip()
    fake_sidecar_pin = write_fake_pin(case / "sidecar-pin")
    sc = {"url": f"http://127.0.0.1:{side_port}", "digest": Pin.load(fake_sidecar_pin).digest}

    def make_pins(first_pair_file):
        doc = copy.deepcopy(base_pins)
        doc["code_commit"] = code_commit
        doc["repo_root"] = str(root / "src")
        doc["harness_root"] = str(HARNESS)
        doc["observed_path"] = str(observed_path)
        doc["durable_root"] = str(root)
        doc["batch_output_root"] = str(root / "batch-output")
        doc.pop("durable_root_storage", None)
        doc.pop("storage", None)
        doc["launch_wrapper"] = {"path": str(root / "launch_wrapper.py"),
                                 "sha256": sha(root / "launch_wrapper.py")}
        doc["lease_runner"] = {"path": str(root / "lease_runner.py"),
                               "sha256": sha(root / "lease_runner.py")}
        doc["lease_lock_dir"] = str(root / "r1_locks")
        doc["lease_record_dir"] = str(root / "lease-records")
        doc["a4_pins"] = {
            "sidecar": {"url": sc["url"], "expected_digest": sc["digest"]},
            "x_model": {"path": str(x_model), "sha256": sha(x_model)},
        }
        doc["bindings"] = {
            "x_model": {"path": str(x_model), "sha256": sha(x_model)},
            "donor_counts": {"path": str(root / "donor_counts_by_cell_and_fold.json"),
                             "sha256": sha(root / "donor_counts_by_cell_and_fold.json")},
            "folds": {"path": str(root / "folds.json"), "sha256": sha(root / "folds.json")},
            "seed_registry": {"path": str(roster_path), "sha256": sha(roster_path)},
        }
        if proposer_sleeper:
            proposer_argv = [PY, "-B", "-c", "import time; time.sleep(1000)"]
        else:
            proposer_argv = [str(fake_server), "-m", str(fake_model), "--host", "127.0.0.1",
                             "--port", str(prop_port), "--alias", "gemma4_31b"]
        doc["runtime"] = {
            "proposer_model_path": str(fake_model),
            "proposer_server_path": str(fake_server),
            "proposer_health_url": prop_health,
            "sidecar_health_url": sidecar_health_url,
            "proposer_service_argv": proposer_argv,
            "sidecar_service_argv": [PY, "-B", str(deploy / "stub_sidecar.py"),
                                     str(case), str(side_port)],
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
        allowed_hours = allowed_seconds / 3600.0
        limits["pair_hours_first"] = allowed_hours
        limits["pair_hours_retry"] = 0.0
        limits["bounded_pair_hours_per_campaign"] = min(
            float(base_pins["limits"]["bounded_pair_hours_per_campaign"]),
            allowed_hours * 0.2)
        limits["manager_request_timeout_s"] = 2.5
        limits["audit_fits"] = 40 if first_pair_file else 2240
        limits["max_attempts"] = 2
        doc["limits"] = limits
        doc["admissible_campaign_ids"] = list(first_ids if first_pair_file else full_ids)
        doc["first_pair_campaign_ids"] = list(first_ids)
        return doc

    write_json(root / "pins-first-pair.json", make_pins(True))
    write_json(root / "pins-full.json", make_pins(False))
    env = os.environ.copy()
    env.update({
        "PATH": str(fakebin) + ":" + env.get("PATH", ""),
        "PYTHONPATH": str(shim),
        "AR_HARNESS_ROOT": str(HARNESS),
        "PYTHONDONTWRITEBYTECODE": "1",
        "A4_TEST_ROOT": str(root),
        "A4_TEST_HARNESS": str(HARNESS),
        "A4_WATCHDOG_MARGIN_SECONDS": str(margin_seconds),
        "A4_WATCHDOG_GRACE_SECONDS": str(grace_seconds),
    })
    return {"name": name, "case": case, "root": root, "env": env,
            "allowed_seconds": allowed_seconds, "margin_seconds": margin_seconds,
            "observed_path": observed_path, "at_rest_sha": at_rest_sha,
            "first_ids": first_ids, "roster": roster,
            "hang_target": hang_target}


def start_services(cx, *, background=False):
    cmd = ["bash", str(cx["root"] / "scripts" / "start_services.sh")]
    t0 = time.time()
    if background:
        return subprocess.Popen(cmd, env=cx["env"], stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, text=True), t0
    proc = subprocess.run(cmd, env=cx["env"], capture_output=True, text=True, timeout=90)
    return proc, t0


def finish_case(cx, started_epoch, deadline_epoch, *, expect_limit, label):
    root = cx["root"]
    if expect_limit:
        ok = wait_until(lambda: (root / "pair-hours-limit.json").is_file(), 5.0)
        check(f"{label}_limit_file_written", ok, str(root / "pair-hours-limit.json"))
    starts = start_records(root)
    wd_start = starts.get("watchdog", [])
    wd_pid = wd_start[-1][1].get("pid") if wd_start else None
    wd_ticks = wd_start[-1][1].get("start_ticks") if wd_start else None
    wait_until(lambda: not proc_alive(wd_pid, wd_ticks) if wd_pid else True, 5.0)
    stops = stop_records(root)
    ended = time.time()
    check(f"{label}_service_records_closed",
          records_closed(root) and set(starts) >= {"proposer", "sidecar", "watchdog"}
          and all(len(stops.get(k, [])) >= 1 for k in ("proposer", "sidecar", "watchdog")),
          {"starts": {k: len(v) for k, v in starts.items()},
           "stops": {k: len(v) for k, v in stops.items()}})
    check(f"{label}_watchdog_process_gone",
          wd_pid is not None and not proc_alive(wd_pid, wd_ticks),
          {"pid": wd_pid})
    all_started = {k: v[-1][1] for k, v in starts.items()}
    alive = {k: (d.get("pid"), d.get("start_ticks"))
             for k, d in all_started.items()
             if proc_alive(d.get("pid"), d.get("start_ticks"))}
    check(f"{label}_recorded_services_gone", alive == {}, alive)
    left = root_processes(root)
    check(f"{label}_no_remaining_root_processes", left == [], left)
    hours = used_hours(root)
    check(f"{label}_hours_counted", hours > 0.0, hours)
    elapsed = ended - started_epoch
    check(f"{label}_ended_within_allowance", elapsed <= cx["allowed_seconds"] + 0.75,
          {"elapsed_s": round(elapsed, 3), "allowed_s": cx["allowed_seconds"]})
    if expect_limit:
        limit = read_json(root / "pair-hours-limit.json")
        allowed_hours = cx["allowed_seconds"] / 3600.0
        check(f"{label}_limit_record",
              limit.get("status") == "limit_enforced"
              and limit.get("allowed_pair_hours") == allowed_hours
              and limit.get("final_pair_hours", 1e9) <= allowed_hours + 1e-9
              and limit.get("services_remaining") == []
              and limit.get("observed_lease_at_end") is False,
              {"status": limit.get("status"), "final_pair_hours": limit.get("final_pair_hours"),
               "allowed_hours": allowed_hours,
               "after_deadline_s": limit.get("seconds_from_deadline_to_stop"),
               "running_jobs": limit.get("running_jobs"),
               "services_remaining": limit.get("services_remaining"),
               "observed_lease_at_end": limit.get("observed_lease_at_end")})
        return limit
    else:
        check(f"{label}_no_limit_file", not (root / "pair-hours-limit.json").exists(), None)
        return None


def main():
    # A. idle services with no job: watchdog deadline stops both services.
    cx = build_case("idle", allowed_seconds=6.0, margin_seconds=1.5, grace_seconds=2.0)
    proc, t0 = start_services(cx)
    check("idle_start_services_rc0", proc.returncode == 0, {"rc": proc.returncode,
                                                          "stderr": proc.stderr[-500:]})
    limit = finish_case(cx, t0, None, expect_limit=True, label="idle")
    check("idle_running_jobs_empty", limit.get("running_jobs") == [],
          limit.get("running_jobs"))
    check("idle_deadline_near_margin",
          0 <= float(limit.get("seconds_from_deadline_to_stop", 99)) < cx["margin_seconds"],
          {"after_deadline_s": limit.get("seconds_from_deadline_to_stop"),
           "margin_s": cx["margin_seconds"]})

    # B. normal shutdown before the deadline.
    cx = build_case("normal", allowed_seconds=30.0, margin_seconds=3.0, grace_seconds=2.0)
    proc, t0 = start_services(cx)
    check("normal_start_services_rc0", proc.returncode == 0,
          {"rc": proc.returncode, "stderr": proc.stderr[-500:]})
    time.sleep(0.5)
    stop = subprocess.run(["bash", str(cx["root"] / "scripts" / "stop_services.sh")],
                          env=cx["env"], capture_output=True, text=True, timeout=60)
    check("normal_stop_services_rc0", stop.returncode == 0,
          {"rc": stop.returncode, "stderr": stop.stderr[-500:]})
    finish_case(cx, t0, None, expect_limit=False, label="normal")

    # C. service start that never gets healthy: deadline ends the wait and services.
    cx = build_case("never_healthy", allowed_seconds=6.0, margin_seconds=1.5,
                    grace_seconds=2.0, proposer_sleeper=True)
    p, t0 = start_services(cx, background=True)
    try:
        out, err = p.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        p.kill()
        out, err = p.communicate()
    check("never_healthy_start_failed", p.returncode != 0,
          {"rc": p.returncode, "stderr": err[-500:]})
    limit = finish_case(cx, t0, None, expect_limit=True, label="never_healthy")
    check("never_healthy_no_batch_output", not (cx["root"] / "batch-output").exists(), None)
    check("never_healthy_running_jobs_empty", limit.get("running_jobs") == [],
          limit.get("running_jobs"))

    # D. proposer call that never returns: deadline ends the running job via the lease wrapper.
    hang_case = None
    # build first to know hang target campaign/arm; use first ids
    cx = build_case("hang", allowed_seconds=35.0, margin_seconds=4.0, grace_seconds=2.0)
    first_id = cx["first_ids"][0]
    cid, arm = first_id.rsplit(":", 1)
    env = dict(cx["env"])
    env.update({"A4_TEST_HANG_CAMPAIGN": cid, "A4_TEST_HANG_ARM": arm,
                "A4_TEST_HANG_ATTEMPT": "1", "A4_TEST_SEARCH_LIMIT_SECONDS": "1.0"})
    proc, t0 = start_services(cx)
    check("hang_start_services_rc0", proc.returncode == 0,
          {"rc": proc.returncode, "stderr": proc.stderr[-500:]})
    batch_env = dict(env)
    batch_cmd = ["bash", str(cx["root"] / "scripts" / "start_first_pair.sh"), "test-job-27-hang"]
    bp = subprocess.Popen(batch_cmd, env=batch_env, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, text=True)
    wait_until(lambda: (cx["root"] / "pair-hours-limit.json").is_file(), 60.0)
    try:
        bout, berr = bp.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        bp.kill()
        bout, berr = bp.communicate()
    limit = finish_case(cx, t0, None, expect_limit=True, label="hang")
    check("hang_job_ended_nonzero", bp.returncode != 0,
          {"rc": bp.returncode, "stdout_tail": bout[-400:], "stderr_tail": berr[-400:]})
    jobs = limit.get("running_jobs") or []
    check("hang_job_killed_via_lease_wrapper",
          len(jobs) == 1 and "TERM_wrapper" in jobs[0].get("actions", [])
          and jobs[0].get("wrapper_gone") is True
          and jobs[0].get("descendants_remaining") == [],
          jobs)
    attempt_root = cx["root"] / "batch-output" / "attempts" / cid / arm / "attempt-01"
    check("hang_partial_records_kept",
          attempt_root.is_dir() and any(attempt_root.iterdir()),
          {"attempt_dir": str(attempt_root),
           "exists": attempt_root.is_dir(),
           "files": sorted(p.name for p in attempt_root.iterdir()) if attempt_root.is_dir() else []})
    check("hang_observed_restored",
          sha(cx["observed_path"]) == cx["at_rest_sha"]
          and limit.get("observed_lease_at_end") is False,
          {"observed_lease_at_end": limit.get("observed_lease_at_end")})

    # E1. watchdog killed: no job starts.
    cx = build_case("watchdog_killed_start", allowed_seconds=60.0, margin_seconds=3.0,
                    grace_seconds=2.0)
    proc, t0 = start_services(cx)
    check("wk_start_rc0", proc.returncode == 0,
          {"rc": proc.returncode, "stderr": proc.stderr[-500:]})
    wd = start_records(cx["root"])["watchdog"][-1][1]
    os.kill(wd["pid"], signal.SIGKILL)
    wait_until(lambda: not proc_alive(wd["pid"], wd["start_ticks"]), 5.0)
    check("wk_killed_dead", not proc_alive(wd["pid"], wd["start_ticks"]), wd["pid"])
    jref = subprocess.run(
        ["bash", str(cx["root"] / "scripts" / "start_first_pair.sh"), "test-job-27-wk"],
        env=cx["env"], capture_output=True, text=True, timeout=90)
    combined = jref.stdout + jref.stderr
    check("wk_job_start_refused",
          jref.returncode != 0 and "watchdog" in combined and "is not alive" in combined
          and not (cx["root"] / "batch-output").exists(),
          {"rc": jref.returncode, "tail": combined[-500:]})
    stop = subprocess.run(["bash", str(cx["root"] / "scripts" / "stop_services.sh")],
                          env=cx["env"], capture_output=True, text=True, timeout=60)
    check("wk_stop_rc0", stop.returncode == 0, {"rc": stop.returncode,
                                               "stderr": stop.stderr[-400:]})
    finish_case(cx, t0, None, expect_limit=False, label="watchdog_killed_start")

    # E2. watchdog killed during a running batch: stops at its next operation.
    cx = build_case("watchdog_killed_batch", allowed_seconds=60.0, margin_seconds=3.0,
                    grace_seconds=2.0)
    first_id = cx["first_ids"][0]
    cid, arm = first_id.rsplit(":", 1)
    env = dict(cx["env"])
    env["A4_TEST_SLOW_FIRST_SECONDS"] = "1.5"
    env["A4_TEST_SEARCH_LIMIT_SECONDS"] = "1.0"
    proc, t0 = start_services(cx)
    check("wkb_start_rc0", proc.returncode == 0,
          {"rc": proc.returncode, "stderr": proc.stderr[-500:]})
    bp = subprocess.Popen(
        ["bash", str(cx["root"] / "scripts" / "start_first_pair.sh"), "test-job-27-wkb"],
        env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    att = cx["root"] / "batch-output" / "attempts" / cid / arm / "attempt-01"
    ok = wait_until(lambda: att.is_dir(), 60.0)
    check("wkb_first_attempt_started", ok, str(att))
    wd = start_records(cx["root"])["watchdog"][-1][1]
    kill_epoch = time.time()
    os.kill(wd["pid"], signal.SIGKILL)
    try:
        bout, berr = bp.communicate(timeout=30)
    except subprocess.TimeoutExpired:
        bp.kill()
        bout, berr = bp.communicate()
    check("wkb_batch_stopped",
          bp.returncode != 0 and time.time() - kill_epoch <= 8.0,
          {"rc": bp.returncode, "seconds_after_kill": round(time.time() - kill_epoch, 3),
           "stdout_tail": bout[-500:], "stderr_tail": berr[-500:]})
    br_path = cx["root"] / "batch-output" / "batch_result.json"
    br = read_json(br_path) if br_path.is_file() else None
    attempts = sorted(
        p.relative_to(cx["root"] / "batch-output" / "attempts").as_posix()
        for p in (cx["root"] / "batch-output" / "attempts").glob("*/*/attempt-*") if p.is_dir())
    check("wkb_stops_at_next_operation",
          br is not None and br.get("status") == "STOPPED"
          and "WatchdogLost" in str(br.get("stop_reason"))
          and br.get("attempts_run") == 1 and len(attempts) == 1,
          {"batch_result": None if br is None else {k: br.get(k) for k in
                                                    ("status", "stop_reason", "attempts_run")},
           "attempts": attempts})
    stop = subprocess.run(["bash", str(cx["root"] / "scripts" / "stop_services.sh")],
                          env=cx["env"], capture_output=True, text=True, timeout=60)
    check("wkb_stop_rc0", stop.returncode == 0, {"rc": stop.returncode,
                                                "stderr": stop.stderr[-400:]})
    finish_case(cx, t0, None, expect_limit=False, label="watchdog_killed_batch")

    RESULT["finished_utc"] = utc()
    RESULT["ok"] = not RESULT["failures"]
    out = BASE / "result.json"
    write_json(out, RESULT)
    log(f"RESULT {len(RESULT['checks']) - len(RESULT['failures'])}/{len(RESULT['checks'])} "
        f"ok={RESULT['ok']} failures={RESULT['failures']} result_sha256={sha(out)}")
    return 0 if RESULT["ok"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
