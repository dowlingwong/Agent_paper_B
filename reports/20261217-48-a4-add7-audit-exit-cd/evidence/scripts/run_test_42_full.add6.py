#!/home/dwong/anaconda3/bin/python3
"""One scripted run of the real §4A root scripts in a throwaway /tmp copy (compute/20261217-27 part 2).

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

REAL_ROOT = Path(os.environ.get("A4_TEST_REAL_ROOT", "/work/dwong/pbc-20261216-19-a4"))
HARNESS = Path("/ceph/dwong/pbc-20261216-16-a4/harness")
PYDEPS = Path("/ceph/dwong/pbc-20261216-16-a4/pydeps")
PY = "/home/dwong/anaconda3/bin/python3"
AUDIT_WORKER_PIN = {
    "worker_python": "/ceph/dwong/r1_prepare_20261025/venv/bin/python3",
    "worker_prefix": "/ceph/dwong/r1_prepare_20261025/venv",
    "worker_versions": {"numpy": "2.4.4", "pandas": "3.0.3",
                        "scikit-learn": "1.8.0", "scipy": "1.17.1"},
    "package_list_sha256": "a089bbf1fc7522a596631f4dd9535a18866336ff18edbbae14932106d94f16d3",
}
AUDIT_DATA_CACHES_PIN = {
    "root": "/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z",
    "tree_sha256": {
        "openml_breast_w": "c07486003c351332ada3af669be284a94d929dba0568f7f6f87c2cd2ec0c623d",
        "openml_climate": "20bae0312d3750efc45632fe893e7b6a2719a907e3bfad46b47af5b8ad900c96",
        "openml_credit_approval": "f8560292acaba9713915f19307ea85c34d95c8a636463cef977bd134f6fa679a",
        "openml_ionosphere": "d6c036c746ef15dccd56637c1fa166430612bb6c95bc133ba217b4b2b0239635",
        "openml_sonar": "7946ab0063d6a627c59f3f9363a976377f7277fc4a02490a69a0517ca76f3cb3",
        "openml_wdbc": "0050c06b866ce8663b4b91654274d381115341a63151639509ac2dc8cc55a2a1",
    },
}
AUDIT_THREAD_VARS_PIN = {
    "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
    "OPENBLAS_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1",
}
BASE = Path(sys.argv[1]).resolve()
ROOT = BASE / "root"
COPY_ROOT = BASE / "copyB"
ROOT_SAVED = BASE / "rootA-saved"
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


RESULT = {"task": "compute/20261217-42-root-rehearsal", "mode": "scripted_tmp_run", "host": socket.gethostname(),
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


def dtool(mode, *args, root=None, input_bytes=None):
    r = Path(root or ROOT)
    cmd = [PY, "-B", str(r / "scripts" / "durable_copy.py"), mode, "--root", str(r), *[str(a) for a in args]]
    return subprocess.run(cmd, input=input_bytes, capture_output=True, timeout=600)


def _copy_rel_files(src_root, dst_root, rels):
    for rel in rels:
        src = Path(src_root) / rel
        dst = Path(dst_root) / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def static_copy_b():
    COPY_ROOT.mkdir(parents=True, exist_ok=True)
    for fname in ("a4_job.py", "a4_start_check.py", "lease_runner.py", "launch_wrapper.py",
                  "pins-full.json", "pins-first-pair.json", "roster.json", "x_model.json",
                  "donor_counts_by_cell_and_fold.json", "folds.json", "observed.json",
                  "clientdeps.sha256"):
        if (ROOT / fname).is_file():
            shutil.copy2(ROOT / fname, COPY_ROOT / fname)
    for sub in ("scripts", "data_cache_20261127T134927Z", "clientdeps"):
        src = ROOT / sub
        dst = COPY_ROOT / sub
        if dst.exists():
            shutil.rmtree(dst)
        if src.is_dir():
            shutil.copytree(src, dst)
    if not (COPY_ROOT / "src").is_dir():
        shutil.copytree(ROOT / "src", COPY_ROOT / "src", symlinks=True)


def copy_pair_to_b(campaign_id):
    p = dtool("prepare-pair", "--campaign-id", campaign_id, root=ROOT)
    info = json.loads(p.stdout.decode())
    if p.returncode != 0 or not info.get("ok"):
        raise RuntimeError(f"prepare-pair failed: {p.stderr[-400:]}")
    filelist = [line for line in (ROOT / info["filelist"]).read_text().splitlines() if line]
    _copy_rel_files(ROOT, COPY_ROOT, filelist)
    for rel in (info["list"], info["filelist"]):
        dst = COPY_ROOT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
    for root in (ROOT, COPY_ROOT):
        v = dtool("verify-list", "--list", info["list"], root=root)
        if v.returncode != 0:
            raise RuntimeError(f"verify-list failed at {root}: {v.stdout} {v.stderr}")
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
        if wr.returncode != 0:
            raise RuntimeError(f"write-receipt failed at {root}: {wr.stderr}")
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
        dst = COPY_ROOT / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
    for root in (ROOT, COPY_ROOT):
        v = dtool("verify-list", "--list", info["list"], root=root)
        if v.returncode != 0:
            raise RuntimeError(f"final verify-list failed at {root}: {v.stdout} {v.stderr}")
    return info


def main():
    # ---------------------------------------------------------------- setup root copy
    if ROOT.exists():
        raise SystemExit(f"refusing existing test root {ROOT}")
    log(f"copying real root {REAL_ROOT} -> {ROOT}")
    subprocess.run(["cp", "-a", str(REAL_ROOT), str(ROOT)], check=True)
    EXPECTED_CODE = subprocess.check_output(
        ["git", "-C", str(REAL_ROOT / "src"), "rev-parse", "HEAD"], text=True).strip()
    RESULT["code_commit"] = EXPECTED_CODE
    for fname in ("a4_job.py", "lease_runner.py", "a4_start_check.py", "launch_wrapper.py"):
        src_file = STAGE / fname
        if src_file.is_file():
            shutil.copy2(src_file, ROOT / fname)
            (ROOT / fname).chmod(0o755)
    for sname in ("resume_after_stop.sh", "run_audit.sh", "start_services.sh", "stop_services.sh",
                  "run_blinded_summary.sh", "start_first_pair.sh", "start_continuation.sh",
                  "make_publication_list.sh", "pair_hours_watchdog.py", "durable_copy.py",
                  "allocation_backstop.py", "allocation_common.py", "allocation_scope.py"):
        src_script = STAGE / "scripts" / sname
        if src_script.is_file():
            shutil.copy2(src_script, ROOT / "scripts" / sname)
            (ROOT / "scripts" / sname).chmod(0o755)
    for script in sorted((ROOT / "scripts").glob("*.sh")):
        txt = script.read_text()
        for old_root in (str(REAL_ROOT), "/work/dwong/pbc-20261216-19-a4"):
            if old_root in txt:
                txt = txt.replace(old_root, str(ROOT))
        if txt != script.read_text():
            script.write_text(txt)
        script.chmod(0o755)
    cache_src = Path("/work/dwong/screen_fix_20261127/data_cache_20261127T134927Z")
    cache_dst = ROOT / "data_cache_20261127T134927Z"
    if not cache_dst.is_dir():
        shutil.copytree(cache_src, cache_dst)
    ALLOWED_PROD = 'ALLOWED_DURABLE_ROOTS = ("/var/tmp/pbc-20261217-39-a4", "/work/dwong/pbc-20261217-39-a4/campaign-copy")'
    stage_wrapper_text = (STAGE / "launch_wrapper.py").read_text()
    check("wrapper_prod_allowlist_exact",
          stage_wrapper_text.count(ALLOWED_PROD) == 1
          and "STOP: wrapper root" in stage_wrapper_text,
          {"has_exact_allowlist": stage_wrapper_text.count(ALLOWED_PROD) == 1})
    test_wrapper_text = stage_wrapper_text.replace(
        ALLOWED_PROD, f'ALLOWED_DURABLE_ROOTS = ("{ROOT}", "{COPY_ROOT}")')
    (ROOT / "launch_wrapper.py").write_text(test_wrapper_text)
    (ROOT / "launch_wrapper.py").chmod(0o755)
    wrapper_root_sha = sha(ROOT / "launch_wrapper.py")
    wrong_root = BASE / "wrongroot"
    wrong_root.mkdir(exist_ok=True)
    shutil.copy2(STAGE / "launch_wrapper.py", wrong_root / "launch_wrapper.py")
    wrong_proc = subprocess.run([PY, "-B", str(wrong_root / "launch_wrapper.py"), "verify"],
                                capture_output=True, text=True, timeout=60)
    check("wrapper_wrong_root_refused",
          wrong_proc.returncode == 78 and "STOP: wrapper root" in wrong_proc.stderr,
          {"rc": wrong_proc.returncode, "stderr": wrong_proc.stderr[-300:]})
    start_services_text = (STAGE / "scripts" / "start_services.sh").read_text()
    check("start_services_model_path_local",
          'base=root / "models" / "qwen3.5-4b-base"' in start_services_text
          and "/work/dwong/paperb" not in start_services_text,
          {})
    check("start_services_clientdeps_check_present",
          "sha256sum -c clientdeps.sha256" in start_services_text
          and start_services_text.index("sha256sum -c clientdeps.sha256")
              < start_services_text.index('exec "$PY" -B - "$ROOT"')
          and "clientdeps digest check failed" in start_services_text,
          {"has_check": "sha256sum -c clientdeps.sha256" in start_services_text})
    head = subprocess.check_output(["git", "-C", str(ROOT / "src"), "rev-parse", "HEAD"], text=True).strip()
    porcelain = subprocess.check_output(
        ["git", "-C", str(ROOT / "src"), "status", "--porcelain", "--untracked-files=all"], text=True).strip()
    check("test_src_head_matches_real_root", head == EXPECTED_CODE, {"head": head, "expected": EXPECTED_CODE})
    check("test_src_clean", porcelain == "", porcelain)
    def _norm_wrapper(path):
        txt = path.read_text()
        txt = txt.replace(ALLOWED_PROD, "<ALLOWED_ROOTS>")
        txt = txt.replace(f'ALLOWED_DURABLE_ROOTS = ("{ROOT}", "{COPY_ROOT}")', "<ALLOWED_ROOTS>")
        return txt
    check("launch_wrapper_digest_kept",
          _norm_wrapper(ROOT / "launch_wrapper.py") == _norm_wrapper(STAGE / "launch_wrapper.py"),
          {"root_sha": sha(ROOT / "launch_wrapper.py"), "stage_sha": sha(STAGE / "launch_wrapper.py")})
    check("lease_runner_digest_staged",
          sha(ROOT / "lease_runner.py") == sha(STAGE / "lease_runner.py"),
          {"root": sha(ROOT / "lease_runner.py"), "stage": sha(STAGE / "lease_runner.py")})
    staged_names = ["a4_job.py", "lease_runner.py", "a4_start_check.py", "launch_wrapper.py"] + [
        "scripts/" + n for n in ("resume_after_stop.sh", "run_audit.sh", "start_services.sh",
                                "stop_services.sh", "run_blinded_summary.sh", "start_first_pair.sh",
                                "start_continuation.sh", "make_publication_list.sh",
                                "pair_hours_watchdog.py", "durable_copy.py", "allocation_backstop.py",
                                "allocation_common.py", "allocation_scope.py")]
    def _norm_script(path):
        txt = path.read_text()
        for root in (str(REAL_ROOT), "/work/dwong/pbc-20261216-19-a4", str(ROOT)):
            txt = txt.replace(root, "<ROOT>")
        return txt

    def _stage_file_matches(n):
        if n.startswith("scripts/") and n.endswith(".sh"):
            return (ROOT / n).is_file() and _norm_script(ROOT / n) == _norm_script(STAGE / n)
        if n == "launch_wrapper.py":
            return (ROOT / n).is_file() and _norm_wrapper(ROOT / n) == _norm_wrapper(STAGE / n)
        return (ROOT / n).is_file() and sha(ROOT / n) == sha(STAGE / n)
    check("stage_files_staged",
          all(_stage_file_matches(n) for n in staged_names),
          {"staged": {n: sha(STAGE / n) for n in staged_names if (STAGE / n).is_file()},
           "root_scripts": {n: sha(ROOT / n) for n in staged_names if n.startswith("scripts/") and (ROOT / n).is_file()}})
    cd_dir = ROOT / "clientdeps"
    cd_list = ROOT / "clientdeps.sha256"
    cd_files = sorted(p.relative_to(ROOT).as_posix() for p in cd_dir.rglob("*") if p.is_file()) if cd_dir.is_dir() else []
    cd_rows = {}
    cd_bad = []
    if cd_list.is_file():
        for line in cd_list.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            parts = line.split("  ", 1)
            if len(parts) != 2:
                cd_bad.append("malformed")
                continue
            digest, rel = parts
            cd_rows[rel] = digest
            target = ROOT / rel
            if rel.startswith("/") or ".." in rel.split("/") or not rel.startswith("clientdeps/") \
                    or target.is_symlink() or not target.is_file() or sha(target) != digest:
                cd_bad.append(rel)
    check("clientdeps_folder_and_digest_list",
          cd_dir.is_dir() and cd_list.is_file() and len(cd_rows) > 0 and not cd_bad
          and sorted(cd_rows) == cd_files,
          {"files": len(cd_files), "listed": len(cd_rows), "bad": cd_bad[:5],
           "list_sha256": sha(cd_list) if cd_list.is_file() else None})
    RESULT["clientdeps"] = {"files": len(cd_files), "list_sha256": sha(cd_list) if cd_list.is_file() else None}
    RESULT["new_digests"] = {n: sha(STAGE / n) for n in staged_names if (STAGE / n).is_file()}
    RESULT["new_digests"]["deploy/shim/sitecustomize.py"] = sha(DEPLOY / "shim" / "sitecustomize.py")
    RESULT["test_copy_digests"] = {n: sha(ROOT / n) for n in staged_names if (ROOT / n).is_file()}
    RESULT["pre_deploy_real_root_digests"] = {n: sha(REAL_ROOT / n) for n in staged_names if (REAL_ROOT / n).is_file()}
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
    proposer_log = BASE / "proposer_requests.log"
    if proposer_log.exists():
        proposer_log.unlink()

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
        first_start = roster["starts"][0]
        second_start = next(s for s in roster["starts"] if s["task"].startswith("openml_"))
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
            "tasks": {
                "digits_mlp": {"means": [0.0] * len(base_features),
                               "sds": [1.0] * len(base_features),
                               "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y},
                second_start["task"]: {"means": [0.0] * len(base_features),
                                       "sds": [1.0] * len(base_features),
                                       "ids": ["r1"], "X": [[0.0] * len(features)], "Y": [y], "T": y},
            },
        }
        x_model = ROOT / "x_model.json"
        x_model.write_bytes(json.dumps(x_payload, sort_keys=True, separators=(",", ":")) .encode() + b"\n")

        # observed at rest
        observed = {
            "model": "NVIDIA L40S", "proposer_model": "gemma4_31b", "memory_check": "pass",
            "lease": False, "gpu_uuid": "GPU-TEST-PROPOSER", "driver": "570.211.01",
            "memory_total": 46068, "memory_free": 31000, "other_processes_start": 0,
            "other_processes_end": 0, "request": "scripted temp test", "scope": "tier-2 temp test",
            "environment_freeze": "fake", "host_class": socket.gethostname().split(".")[0],
            "lease_path": str(ROOT / "r1_locks" / "GPU-TEST-PROPOSER.lock"),
            "chunk_start_utc": "2026-12-16T00:00:00Z",
        }
        observed_path = ROOT / "observed.json"
        write_json(observed_path, observed)
        at_rest_sha = sha(observed_path)

        full_ids = [f"{s['campaign_id']}:{arm}" for s in (first_start, second_start) for arm in s["arm_order"]]
        first_ids = [f"{first_start['campaign_id']}:{arm}" for arm in first_start["arm_order"]]
        assert len(full_ids) == 4 and len(first_ids) == 2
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
            cd_inv = sorted(p.relative_to(ROOT).as_posix()
                            for p in (ROOT / "clientdeps").rglob("*") if p.is_file())
            doc["clientdeps"] = {
                "path": str(ROOT / "clientdeps"),
                "list_path": str(ROOT / "clientdeps.sha256"),
                "sha256": sha(ROOT / "clientdeps.sha256"),
                "file_count": len(cd_inv),
            }
            doc["audit_worker"] = copy.deepcopy(AUDIT_WORKER_PIN)
            doc["audit_data_caches"] = copy.deepcopy(AUDIT_DATA_CACHES_PIN)
            doc["audit_data_caches"]["root"] = str(ROOT / "data_cache_20261127T134927Z")
            doc["d3"]["data_cache_root"] = str(ROOT / "data_cache_20261127T134927Z")
            doc["audit_thread_vars"] = copy.deepcopy(AUDIT_THREAD_VARS_PIN)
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
                             "--port", str(prop_port), "--alias", "gemma4_31b",
                             "--log", str(proposer_log)]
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
            d3["route"]["host"] = socket.gethostname().split(".")[0]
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

        # Planted: tampered clientdeps refuses before any service starts.
        cd_tamper = sorted(p for p in (ROOT / "clientdeps").rglob("*") if p.is_file())[0]
        cd_tamper_orig = cd_tamper.read_bytes()
        cd_tamper_orig_sha = sha(cd_tamper)
        cd_tamper.write_bytes(cd_tamper_orig + b"\n")
        p_cd_bad = run_script("00a2_clientdeps_tamper_refused",
                              ROOT / "scripts" / "start_services.sh", [],
                              expect_rc=2)
        comb_cd = p_cd_bad.stdout + p_cd_bad.stderr
        cd_tamper.write_bytes(cd_tamper_orig)
        check("clientdeps_tamper_refused_before_services",
              "clientdeps digest check failed" in comb_cd
              and not list(service_dir.glob("service-start-*.json"))
              and sha(cd_tamper) == cd_tamper_orig_sha
              and not (ROOT / "allocation-token").exists(),
              {"rc": p_cd_bad.returncode, "tail": comb_cd[-400:]})
        run_script("00b_start_services_a", ROOT / "scripts" / "start_services.sh", [], expect_rc=0)
        start_files = sorted(service_dir.glob("service-start-*.json"))
        by_service = {}
        for path in start_files:
            doc = read_json(path)
            by_service.setdefault(doc.get("service"), []).append((path, doc))
        check("planted_start_services_records",
              set(by_service) == {"proposer", "sidecar", "watchdog", "backstop"}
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
              len(stop_files) == 4
              and {read_json(q).get("service") for q in stop_files} == {"proposer", "sidecar", "watchdog", "backstop"},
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
              set(latest_starts) == {"proposer", "sidecar", "watchdog", "backstop"}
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
              and set(ph_first.get("running_services", {})) == {"proposer", "sidecar", "watchdog", "backstop"}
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

        # ------------------------------------------------------------ 03b first-pair durable copy gate
        static_copy_b()
        before_gate_attempts = {p.relative_to(ROOT).as_posix() for p in attempt_dirs()}
        before_gate_br = sha(ROOT / "batch-output" / "batch_result.json")
        p_gate = run_script("03b_continuation_without_first_pair_copy",
                            ROOT / "scripts" / "start_continuation.sh",
                            ["test-job-23-cont-blocked"], expect_rc=None)
        check("continuation_refused_without_first_pair_copy",
              p_gate.returncode != 0
              and "first-pair durable copy is not verified" in (p_gate.stdout + p_gate.stderr)
              and {p.relative_to(ROOT).as_posix() for p in attempt_dirs()} == before_gate_attempts
              and sha(ROOT / "batch-output" / "batch_result.json") == before_gate_br
              and sha(observed_path) == at_rest_sha,
              {"rc": p_gate.returncode, "tail": (p_gate.stdout + p_gate.stderr)[-500:]})
        pair_copy_info, first_receipt = copy_pair_to_b(first_start["campaign_id"])
        check("first_pair_copy_verified_both_sides",
              pair_copy_info.get("ok") is True and pair_copy_info.get("count", 0) > 0
              and (ROOT / "durable-copy" / "pairs" / f"{first_start['campaign_id']}.json").is_file()
              and sha(ROOT / "durable-copy" / "pairs" / f"{first_start['campaign_id']}.sha256")
              == sha(COPY_ROOT / "durable-copy" / "pairs" / f"{first_start['campaign_id']}.sha256")
              == first_receipt["digest_list_sha256"],
              {"count": pair_copy_info.get("count"),
               "list_sha256": pair_copy_info.get("list_sha256")})
        RESULT["first_pair_copy"] = {"count": pair_copy_info.get("count"),
                                     "list_sha256": pair_copy_info.get("list_sha256")}

        # ------------------------------------------------------------ 4 continuation to four campaigns
        env_cont = {
            "A4_TEST_NOOP_CAMPAIGN": second_start["campaign_id"],
            "A4_TEST_NOOP_TRIAL": "2",
            "A4_TEST_INACTIVE_CAMPAIGN": second_start["campaign_id"],
            "A4_TEST_INACTIVE_TRIAL": "3",
            "A4_TEST_LOST_PROPOSER_CAMPAIGN": second_start["campaign_id"],
            "A4_TEST_LOST_PROPOSER_ARM": second_start["arm_order"][0],
            "A4_TEST_LOST_PROPOSER_ATTEMPT": "1",
        }
        run_script("04_continuation", ROOT / "scripts" / "start_continuation.sh",
                   ["test-job-23-cont"], env_extra=env_cont, expect_rc=0)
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
              and br4.get("campaigns_completed") == 4 and br4.get("attempts_run") == 3
              and latest_status == expected_latest
              and len({p.split("/attempt-")[0] for p in
                       (p.relative_to(ROOT / "batch-output" / "attempts").as_posix() for p in all_attempts)}) == 4,
              {"batch_result": {k: br4.get(k) for k in ("status", "campaigns_total", "campaigns_completed", "attempts_run")},
               "latest_status": latest_status})
        # new scripted cases: no-op edit, inactive key on openml_* task, lost proposer with one retry
        lost_arm = second_start["arm_order"][0]
        lost_attempt1 = ROOT / "batch-output" / "attempts" / second_start["campaign_id"] / lost_arm / "attempt-01" / "terminal.json"
        lost_attempt2 = ROOT / "batch-output" / "attempts" / second_start["campaign_id"] / lost_arm / "attempt-02" / "terminal.json"
        t_lost1 = read_json(lost_attempt1) if lost_attempt1.is_file() else {}
        t_lost2 = read_json(lost_attempt2) if lost_attempt2.is_file() else {}
        check("continuation_lost_proposer_one_retry",
              t_lost1.get("status") == "INFRASTRUCTURE_STOP"
              and t_lost1.get("stop_class") == "service_lost"
              and t_lost1.get("retry_allowed") is True
              and t_lost2.get("status") == "COMPLETE",
              {"attempt1": {k: t_lost1.get(k) for k in ("status", "stop_class", "retry_allowed")},
               "attempt2": t_lost2.get("status")})
        def _ledger_rows_for(arm):
            base = ROOT / "batch-output" / "attempts" / second_start["campaign_id"] / arm
            attempts = sorted(base.glob("attempt-*"), key=lambda q: int(q.name.split("-")[1]))
            if not attempts:
                return []
            lp = attempts[-1] / "chunk" / "campaigns" / second_start["campaign_id"] / "ledger.jsonl"
            if not lp.is_file():
                return []
            return [json.loads(line) for line in lp.read_text().splitlines() if line.strip()]
        noop_ok = True; inactive_ok = True; case_detail = {}
        for arm in second_start["arm_order"]:
            rows = _ledger_rows_for(arm)
            noop = [r for r in rows if r.get("failure_category") == "proposal_precondition_failed"] if rows else []
            inactive = [r for r in rows if (r.get("extra") or {}).get("control", {}).get("reason") == "inactive_key"] if rows else []
            if not any(r.get("budget_index") == 2 for r in noop):
                noop_ok = False
            if not any(r.get("budget_index") == 3 and str(r.get("decision")) == "skipped" for r in inactive):
                inactive_ok = False
            case_detail[arm] = {"noop_trials": [r.get("budget_index") for r in noop],
                                "inactive_trials": [r.get("budget_index") for r in inactive]}
        check("continuation_noop_edit_precondition", noop_ok, case_detail)
        check("continuation_inactive_key_openml_skip", inactive_ok, case_detail)
        RESULT["scripted_cases"] = {"noop_ok": noop_ok, "inactive_ok": inactive_ok,
                                    "lost_proposer": {"attempt1": t_lost1.get("status"),
                                                      "attempt2": t_lost2.get("status")},
                                    "detail": case_detail}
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
              and sha(ROOT / "launch_wrapper.py") == wrapper_root_sha
              and _norm_wrapper(ROOT / "launch_wrapper.py") == _norm_wrapper(STAGE / "launch_wrapper.py")
              and sha(ROOT / "lease_runner.py") == sha(STAGE / "lease_runner.py"),
              {})

        after_cont_list = dtool("build-final-list", root=ROOT)
        info_after_cont = json.loads(after_cont_list.stdout.decode()) if after_cont_list.stdout.strip() else {}
        check("durable_final_list_after_continuation",
              after_cont_list.returncode == 0 and info_after_cont.get("ok") is True
              and info_after_cont.get("count", 0) > 0
              and (ROOT / "durable-copy" / "records.sha256").is_file(),
              {"count": info_after_cont.get("count"), "list_sha256": info_after_cont.get("list_sha256")})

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
        priv_used = ROOT / "batch-output" / "private_errors.jsonl"
        priv_used_text = priv_used.read_text() if priv_used.is_file() else ""
        check("used_root_without_pair_hours_before_refused",
              used_proc.returncode == 2
              and "pair_hours_before is required" in (combined_used + priv_used_text)
              and {p.relative_to(ROOT).as_posix() for p in attempt_dirs()} == before_batch_dirs
              and sha(ROOT / "batch-output" / "batch_result.json") == before_batch_result_sha,
              {"rc": used_proc.returncode, "stdout_tail": used_proc.stdout[-500:],
               "stderr_tail": used_proc.stderr[-500:],
               "private_tail": priv_used_text[-300:]})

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

        # ------------------------------------------------------------ 4e Local-25 pair check plant (real scripts)
        pair_out = ROOT / "pair-plant-out"
        pair_env = base_env()
        pair_env["A4_TEST_PAIR_MISMATCH_X"] = "1"
        pair_cmd = [PY, "-B", str(ROOT / "lease_runner.py"),
                    "--pins", str(pins_full_path), "--observed", str(ROOT / "observed.json"),
                    "--lock-dir", str(ROOT / "r1_locks"), "--record-dir", str(ROOT / "lease-records"),
                    "--job-id", "test-job-27-pair-plant", "--",
                    PY, "-B", str(ROOT / "launch_wrapper.py"), "batch",
                    "--roster", str(roster_path), "--pins", str(pins_full_path),
                    "--out", str(pair_out), "--job-id", "test-job-27-pair-plant"]
        log(f"RUN 04e_pair_check_plant: {pair_cmd}")
        pair_proc = subprocess.run(pair_cmd, env=pair_env, capture_output=True, text=True, timeout=180)
        (OUT / "04e_pair_check_plant.out").write_text(pair_proc.stdout)
        (OUT / "04e_pair_check_plant.err").write_text(pair_proc.stderr)
        write_json(OUT / "04e_pair_check_plant.rc.json", {"cmd": pair_cmd, "rc": pair_proc.returncode})
        try:
            pair_result = json.loads(pair_proc.stdout)
        except Exception:
            pair_result = None
        pair_attempts = []
        if (pair_out / "attempts").is_dir():
            pair_attempts = sorted(
                p.relative_to(pair_out).as_posix()
                for p in (pair_out / "attempts").glob("*/*/attempt-*") if p.is_dir())
        pair_second_prefix = f"attempts/{second_start['campaign_id']}/"
        check("pair_check_measurement_mismatch_planted",
              pair_proc.returncode == 2 and pair_result is not None
              and pair_result.get("status") == "SCIENCE_STOP"
              and pair_result.get("stop_reason") == "pair_check:measurement_mismatch"
              and pair_result.get("attempts_run") == 2
              and pair_result.get("campaigns_completed") == 2
              and len(pair_attempts) == 2
              and not any(x.startswith(pair_second_prefix) for x in pair_attempts)
              and any(x.get("status") == "measurement_mismatch"
                      for x in pair_result.get("pair_checks", [])),
              {"rc": pair_proc.returncode, "result": pair_result,
               "attempts": pair_attempts, "stderr_tail": pair_proc.stderr[-400:]})
        RESULT["pair_check_plant"] = {
            "status": (pair_result or {}).get("status"),
            "stop_reason": (pair_result or {}).get("stop_reason"),
            "attempts_run": (pair_result or {}).get("attempts_run"),
            "attempts": pair_attempts,
        }
        check("observed_restored_after_pair_plant", sha(observed_path) == at_rest_sha, sha(observed_path))

        # ------------------------------------------------------------ 4f Local-28: first action change with same-trial decision change
        from r1.c3 import a4_pair_check as PC27
        from r1.c3.d3.snapshots import config_sha256 as _cfg_sha27

        def make_action_decision_fixture(base_dir, epoch_kind):
            task = "digits_mlp"
            start_seed = 13000001
            cid = f"{task}__s{start_seed}"
            start = {"task": task, "start_seed": start_seed, "campaign_id": cid,
                     "arm_order": ["F", "X"],
                     "audit_seeds": [13200001 + i for i in range(10)]}
            start_cfg = {"train.py": "X = 1\n"}
            start_sha = _cfg_sha27(dict(start_cfg))
            manifests, attempts, terminals = {}, {}, {}
            for arm in ("F", "X"):
                adir = base_dir / "attempts" / cid / arm / "attempt-01"
                cdir = adir / "chunk" / "campaigns" / cid
                (cdir / "snapshots").mkdir(parents=True, exist_ok=True)
                (cdir / "snapshots" / "final.json").write_text(json.dumps({
                    "schema": "r1_d3_snapshot/v1", "stage": "4a", "arm": arm,
                    "node": task, "instance_id": cid, "w": 0,
                    "start_config": start_cfg, "config_sha256": start_sha, "final": True,
                }, sort_keys=True) + "\n")
                a4_rows = []
                seq = 0
                for trial in range(1, 5):
                    for ep in ("E0", "E1", "E2"):
                        action = "continue"
                        if arm == "X" and trial == 2:
                            if epoch_kind == "E1" and ep == "E1":
                                action = "skip"
                            elif epoch_kind == "E2" and ep == "E2":
                                action = "verify"
                        a4_rows.append({"seq": seq, "prev": "0" * 64, "hash": "0" * 64,
                                        "record": {
                                            "prefix_sha256": hashlib.sha256(f"h-{trial}-{ep}".encode()).hexdigest(),
                                            "proposal_sha256": hashlib.sha256(f"p-{trial}-{ep}".encode()).hexdigest(),
                                            "charges": {"worker_runs_used": trial - 1},
                                            "randomization": {"action_selected": action, "epoch": ep,
                                                              "request_index": trial}}})
                        seq += 1
                (cdir / "a4_ledger.jsonl").write_text(
                    "".join(json.dumps(r, sort_keys=True) + "\n" for r in a4_rows))
                trial_rows = []
                for trial in range(1, 5):
                    row = {
                        "budget_index": trial, "campaign_id": cid, "decision": "kept",
                        "parsed_metrics": {"val_score": 0.5},
                        "execution_status": "success", "validity_status": "valid",
                        "failure_category": None, "training_seed": start_seed,
                        "extra": {"manager": {"scripted": {"seed": start_seed, "repetition": 0}}},
                    }
                    if arm == "X" and trial == 2 and epoch_kind == "E1":
                        row["decision"] = "skipped"
                        row["worker_mode"] = "control_plane"
                        row["parsed_metrics"] = {}
                        row["execution_status"] = "failed"
                        row["training_seed"] = None
                        row["extra"] = {"control": {}}
                    elif arm == "X" and trial == 2 and epoch_kind == "E2":
                        row["decision"] = "discarded"
                        row["extra"]["control"] = {"verify": {
                            "seeds": [20020, 20021],
                            "candidate_metrics": [0.49, 0.49],
                            "incumbent_metrics": [0.52, 0.52]}}
                    trial_rows.append(row)
                (cdir / "ledger.jsonl").write_text(
                    "".join(json.dumps(r, sort_keys=True) + "\n" for r in trial_rows))
                (cdir / "events.jsonl").write_text("".join(
                    json.dumps(e, sort_keys=True) + "\n" for e in [
                        {"campaign_id": cid, "trial_id": f"{cid}-trial-002",
                         "event_type": "llm_call", "payload": {"seed": 777}}]))
                ledger_runs = 0
                for r in trial_rows:
                    mode = str(r.get("worker_mode") or "")
                    executed = not (mode == "control_plane" or mode.endswith("_precheck")
                                    or str(r.get("decision")) in ("skipped", "skip"))
                    if executed:
                        ledger_runs += 1
                manifests[arm] = {
                    "schema": "paperb_a4_campaign_manifest/v2",
                    "a4": {"start": {"campaign_id": cid, "task": task,
                                     "start_seed": start_seed, "repetition": 0}},
                    "d3": {"verify_seed_base": 20000, "verify_split_policy": "vary"},
                }
                attempts[arm] = adir
                terminals[arm] = {
                    "status": "COMPLETE", "campaign_dir": str(cdir),
                    "start_files_sha256": start_sha, "start_seed": start_seed,
                    "repetition": 0, "verify_seed_base": 20000,
                    "spending": {"reconciled": True, "worker_runs": ledger_runs,
                                 "manager_requests": 1},
                }
            return start, manifests, attempts, terminals

        ad_results = {}
        for epoch_kind in ("E1", "E2"):
            base_ad = ROOT / "pair-action-decision" / epoch_kind
            st_ad, man_ad, att_ad, term_ad = make_action_decision_fixture(base_ad, epoch_kind)
            checked_ad = PC27.check_pair(st_ad, man_ad, att_ad, term_ad)
            ad_results[epoch_kind] = {
                "status": checked_ad["public"].get("status"),
                "private_kind": checked_ad["private"].get("kind"),
                "private_row": checked_ad["private"].get("row"),
            }
        check("pair_first_action_decision_change_passes",
              all(ad_results[e]["status"] == "pass"
                  and ad_results[e]["private_kind"] == "execute_action"
                  and ad_results[e]["private_row"] == (4 if e == "E1" else 5)
                  for e in ("E1", "E2")),
              ad_results)
        RESULT["pair_action_decision"] = ad_results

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
              and fd_doc.get("entry_count") == len(fd_doc.get("entries", [])) and fd_doc.get("entry_count") == 6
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
              and exact_state is not None
              and exact_state.get("schema") == "paperb_a4_audit_fits_state/v1"
              and exact_state.get("fits_started") == 60 and exact_state.get("fits_limit") == 60
              and exact_state.get("whole_audit_repeat_used") is False
              and isinstance(exact_state.get("charged_cpu_seconds"), (int, float))
              and abs(float(exact_state.get("charged_cpu_seconds", -1))
                      - float(exact_doc.get("audit_cpu", {}).get("used_child_cpu_seconds", -2))) < 1e-6,
              {"status": exact_doc.get("status") if exact_doc else None,
               "audit_fits": exact_doc.get("audit_fits") if exact_doc else None,
               "state": exact_state})
        check("observed_restored_after_audit_exact", sha(observed_path) == at_rest_sha, sha(observed_path))
        # An initial audit interrupted by the CPU bound after one fit leaves state and records.
        pins_full_cpu_stop_sha = set_audit_limits(60, 11.0 / 3600.0)
        p6i = run_script("06c_audit_interrupted_cpu_budget", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-interrupted", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}"],
                         expect_rc=2, env_extra={"A4_TEST_AUDIT_BURN_FIRST": "1"})
        limit_dir = ROOT / "audit" / "test-job-23-audit-interrupted"
        limit_records_path = limit_dir / "out" / "audit_records.json"
        limit_doc = read_json(limit_records_path) if limit_records_path.is_file() else None
        limit_state = read_json(limit_dir / "out" / "audit_fits_state.json") if (limit_dir / "out" / "audit_fits_state.json").is_file() else None
        limit_receipt = read_json(limit_dir / "audit-cpu-resume-receipt.json") if (limit_dir / "audit-cpu-resume-receipt.json").is_file() else None
        limit_used_seconds = (limit_doc or {}).get("audit_cpu", {}).get("used_child_cpu_seconds")
        limit_fits = int((limit_state or {}).get("fits_started") or 0)
        check("audit_interrupted_records_and_state",
              limit_doc is not None and limit_doc.get("status") == "BUDGET_STOP"
              and limit_fits >= 1
              and limit_doc.get("audit_fits", {}).get("used") == limit_fits
              and limit_doc.get("audit_fits", {}).get("started_this_run") == limit_fits
              and limit_doc.get("audit_fits", {}).get("planned") == 60
              and limit_doc.get("audit_fits", {}).get("limit") == 60
              and limit_doc.get("audit_fits", {}).get("stop") is False
              and limit_doc.get("audit_cpu", {}).get("stop") is True
              and isinstance(limit_used_seconds, (int, float)) and limit_used_seconds > 0
              and limit_state is not None
              and limit_state.get("schema") == "paperb_a4_audit_fits_state/v1"
              and limit_state.get("fits_started") == limit_fits and limit_state.get("fits_limit") == 60
              and limit_state.get("whole_audit_repeat_used") is False
              and isinstance(limit_state.get("charged_cpu_seconds"), (int, float))
              and 0 < float(limit_state.get("charged_cpu_seconds", 0)) <= 11.0 + 1e-6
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
                         "--prior-audit-dir", str(limit_dir), "--repeat-cpu-seconds-bound", "130"],
                        expect_rc=1)
        check("audit_repeat_refused_remaining_fits",
              f"remaining fits {60 - limit_fits} below required 60" in (p6.stdout + p6.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-repeat-refused").exists(),
              {"stderr_tail": (p6.stdout + p6.stderr)[-600:]})
        # Interrupted audit with state file only (no audit_records) is usable after a hard kill.
        state_only = ROOT / "audit" / "test-job-23-audit-state-only"
        (state_only / "out").mkdir(parents=True, exist_ok=True)
        shutil.copy2(limit_dir / "out" / "audit_fits_state.json", state_only / "out" / "audit_fits_state.json")
        repeat_limit = 60 + limit_fits
        pins_full_repeat_state_sha = set_audit_limits(repeat_limit, 4.3)
        p6s = run_script("06e_audit_repeat_state_only_admitted", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-state", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(state_only), "--repeat-cpu-seconds-bound", "130"],
                         expect_rc=0)
        state_dir = ROOT / "audit" / "test-job-23-audit-repeat-state"
        state_doc = read_json(state_dir / "out" / "audit_records.json") if (state_dir / "out" / "audit_records.json").is_file() else None
        state_receipt = read_json(state_dir / "audit-cpu-resume-receipt.json") if (state_dir / "audit-cpu-resume-receipt.json").is_file() else None
        state_final = read_json(state_dir / "out" / "audit_fits_state.json") if (state_dir / "out" / "audit_fits_state.json").is_file() else None
        check("audit_repeat_state_only_admitted",
              state_doc is not None and state_doc.get("status") == "COMPLETE"
              and state_doc.get("audit_fits", {}).get("prior_started") == limit_fits
              and state_doc.get("audit_fits", {}).get("started_this_run") == 60
              and state_doc.get("audit_fits", {}).get("used") == repeat_limit
              and state_doc.get("audit_fits", {}).get("whole_audit_repeat_used") is True
              and state_receipt is not None
              and state_receipt.get("prior_audit_records_sha256") is None
              and "audit_records.json absent after hard kill" in str(state_receipt.get("source", ""))
              and "audit_records.json absent after hard kill" in str(state_receipt.get("audit_fits_source", ""))
              and state_final is not None and state_final.get("whole_audit_repeat_used") is True
              and state_final.get("fits_started") == repeat_limit and state_final.get("fits_limit") == repeat_limit,
              {"status": state_doc.get("status") if state_doc else None,
               "audit_fits": state_doc.get("audit_fits") if state_doc else None,
               "receipt": state_receipt, "state": state_final,
               "stderr_tail": (p6s.stdout + p6s.stderr)[-400:]})
        # A repeat admitted because remaining fits (61 - 1 = 60) cover the full plan and CPU bound.
        pins_full_repeat_admitted_sha = set_audit_limits(repeat_limit, 4.3)
        p7a = run_script("06f_audit_repeat_admitted", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-admitted", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(limit_dir), "--repeat-cpu-seconds-bound", "130"],
                         expect_rc=0)
        constant_repeat_bound = 60 * 8.0
        admitted_dir = ROOT / "audit" / "test-job-23-audit-repeat-admitted"
        audit_records_path = admitted_dir / "out" / "audit_records.json"
        audit_doc = read_json(audit_records_path) if audit_records_path.is_file() else None
        audit_receipt = read_json(admitted_dir / "audit-cpu-resume-receipt.json") if (admitted_dir / "audit-cpu-resume-receipt.json").is_file() else None
        check("audit_records_complete_after_interrupted_repeat",
              audit_doc is not None and audit_doc.get("status") == "COMPLETE"
              and len(audit_doc.get("campaigns", [])) == 4
              and all(c.get("status") == "COMPLETE" for c in audit_doc.get("campaigns", []))
              and len(audit_doc.get("starts", [])) == 2
              and audit_doc.get("audit_fits", {}).get("prior_started") == limit_fits
              and audit_doc.get("audit_fits", {}).get("started_this_run") == 60
              and audit_doc.get("audit_fits", {}).get("used") == repeat_limit
              and audit_doc.get("audit_fits", {}).get("limit") == repeat_limit
              and audit_doc.get("audit_fits", {}).get("admission", {}).get("kind") == "interrupted_repeat"
              and audit_doc.get("audit_fits", {}).get("whole_audit_repeat_used") is True
              and audit_doc.get("audit_fits", {}).get("prior_audit_repeat_used") is False
              and audit_receipt is not None and audit_receipt.get("audit_fits_used_prior") == limit_fits
              and audit_receipt.get("audit_fits_limit") == repeat_limit
              and abs(float(audit_receipt.get("repeat_cpu_seconds_bound", 0)) - max(130.0, constant_repeat_bound)) < 1e-6
              and audit_receipt.get("repeat_cpu_seconds_bound_given") == 130.0
              and abs(float(audit_receipt.get("repeat_cpu_seconds_bound_computed", 0)) - constant_repeat_bound) < 1e-6
              and "AUDIT_REPEAT_CPU_S_PER_FIT" in str(audit_receipt.get("repeat_cpu_seconds_bound_source", ""))
              and "mean" not in str(audit_receipt.get("repeat_cpu_seconds_bound_source", "")).lower()
              and abs(float(audit_receipt.get("admission", {}).get("repeat_cpu_seconds_bound", 0)) - max(130.0, constant_repeat_bound)) < 1e-6
              and audit_doc.get("audit_fits", {}).get("admission", {}).get("repeat_cpu_seconds_bound")
                  is not None
              and abs(float(audit_doc["audit_fits"]["admission"]["repeat_cpu_seconds_bound"]) - max(130.0, constant_repeat_bound)) < 1e-6
              and audit_receipt.get("prior_audit_records_sha256") is not None,
              {"status": audit_doc.get("status") if audit_doc else None,
               "audit_fits": audit_doc.get("audit_fits") if audit_doc else None,
               "receipt": audit_receipt})
        check("observed_restored_after_audit_repeat", sha(observed_path) == at_rest_sha, sha(observed_path))
        # A second whole-audit repeat is refused even with enough fits and CPU remaining.
        pins_full_second_repeat_sha = set_audit_limits(repeat_limit + 60, 4.3)
        p7c = run_script("06f2_second_whole_audit_repeat_refused", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-second-repeat", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(admitted_dir), "--repeat-cpu-seconds-bound", "1"],
                         expect_rc=1)
        check("audit_second_whole_audit_repeat_refused",
              "second whole-audit repeat is not allowed" in (p7c.stdout + p7c.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-second-repeat").exists(),
              {"stderr_tail": (p7c.stdout + p7c.stderr)[-600:]})
        # A repeat refused because the remaining CPU seconds do not cover the bound.
        pins_full_repeat_cpu_refused_sha = set_audit_limits(repeat_limit, 4.3)
        p7b = run_script("06g_audit_repeat_cpu_refused", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-cpu", "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                          "--prior-audit-dir", str(limit_dir), "--repeat-cpu-seconds-bound", "100000"],
                         expect_rc=1)
        check("audit_repeat_cpu_bound_refused",
              "remaining CPU seconds below the required bound" in (p7b.stdout + p7b.stderr)
              and not (ROOT / "audit" / "test-job-23-audit-repeat-cpu").exists(),
              {"stderr_tail": (p7b.stdout + p7b.stderr)[-600:]})
        # With zero started fits but prior CPU use, the repeat bound comes from the code constant.
        zero_dir = ROOT / "audit" / "test-job-23-audit-zero-prior"
        (zero_dir / "out").mkdir(parents=True, exist_ok=True)
        zero_doc = copy.deepcopy(limit_doc)
        zero_doc["audit_fits"]["used"] = 0
        zero_doc["audit_fits"]["started_this_run"] = 0
        zero_doc["audit_cpu"]["used_child_cpu_seconds"] = 0.5
        write_json(zero_dir / "out" / "audit_records.json", zero_doc)
        p7z = run_script("06h_audit_repeat_zero_fits_code_bound", ROOT / "scripts" / "run_audit.sh",
                         ["test-job-23-audit-repeat-zero-bound", "--forecast-digests-commit",
                          f"{PUB_COMMIT}:{pub_rel}", "--prior-audit-dir", str(zero_dir)],
                         expect_rc=0)
        z_dir = ROOT / "audit" / "test-job-23-audit-repeat-zero-bound"
        z_receipt = read_json(z_dir / "audit-cpu-resume-receipt.json") if (z_dir / "audit-cpu-resume-receipt.json").is_file() else None
        z_doc = read_json(z_dir / "out" / "audit_records.json") if (z_dir / "out" / "audit_records.json").is_file() else None
        check("audit_repeat_zero_fits_uses_code_constant",
              z_doc is not None and z_doc.get("status") == "COMPLETE"
              and z_receipt is not None
              and abs(float(z_receipt.get("repeat_cpu_seconds_bound", 0)) - constant_repeat_bound) < 1e-6
              and "AUDIT_REPEAT_CPU_S_PER_FIT" in str(z_receipt.get("repeat_cpu_seconds_bound_source", ""))
              and z_doc.get("audit_fits", {}).get("admission", {}).get("kind") == "interrupted_repeat",
              {"status": (z_doc or {}).get("status"), "receipt": z_receipt,
               "stderr_tail": (p7z.stdout + p7z.stderr)[-600:]})
        # Local-26: audit environment pins are refused before any audit output is created.
        saved_pins = read_json(pins_full_path)
        bad_threads = copy.deepcopy(saved_pins)
        bad_threads["audit_thread_vars"].pop("NUMEXPR_NUM_THREADS")
        write_json(pins_full_path, bad_threads)
        p_env1 = run_script("06i_audit_missing_thread_refused", ROOT / "scripts" / "run_audit.sh",
                            ["test-job-27-audit-no-thread", "--forecast-digests-commit",
                             f"{PUB_COMMIT}:{pub_rel}"], expect_rc=1)
        comb_env1 = p_env1.stdout + p_env1.stderr
        check("audit_missing_thread_pin_refused",
              not (ROOT / "audit" / "test-job-27-audit-no-thread" / "out").exists()
              and "audit_thread_vars" in comb_env1,
              {"stderr_tail": comb_env1[-500:]})
        bad_cache = copy.deepcopy(saved_pins)
        # The scripted plan uses digits_mlp only, so an OpenML tree entry is not read from
        # disk here; plant a representation-only invalid digest and check the pre-output refusal.
        bad_cache["audit_data_caches"]["tree_sha256"]["openml_breast_w"] = "not-a-sha256"
        write_json(pins_full_path, bad_cache)
        p_env2 = run_script("06j_audit_bad_cache_refused", ROOT / "scripts" / "run_audit.sh",
                            ["test-job-27-audit-bad-cache", "--forecast-digests-commit",
                             f"{PUB_COMMIT}:{pub_rel}"], expect_rc=1)
        comb_env2 = p_env2.stdout + p_env2.stderr
        check("audit_bad_cache_digest_refused",
              not (ROOT / "audit" / "test-job-27-audit-bad-cache" / "out").exists()
              and ("cache" in comb_env2 or "digest" in comb_env2),
              {"stderr_tail": comb_env2[-500:]})
        write_json(pins_full_path, saved_pins)
        saved_pins_sha = sha(pins_full_path)
        # Real harness_runner for one audited start (first start pair, latest attempts).
        # Point 3 of the v6 ruling derives the assigned set from roster + pins-full and
        # refuses any narrowed --campaign set.  For this one-start real-worker check use
        # test pins whose admissible set is exactly the first-pair arms, then restore the
        # full pins before the summary and the next checks.
        real_pins = copy.deepcopy(saved_pins)
        real_pins["admissible_campaign_ids"] = list(first_ids)
        write_json(pins_full_path, real_pins)
        real_arms = [latest[(first_start["campaign_id"], a)] for a in first_start["arm_order"]]
        p_real = run_script("06k_audit_real_harness_one_start", ROOT / "scripts" / "run_audit.sh",
                            ["test-job-27-audit-real", "--forecast-digests-commit",
                             f"{PUB_COMMIT}:{pub_rel}",
                             "--campaign", str(real_arms[0]), "--campaign", str(real_arms[1])],
                            env_extra={"A4_TEST_REAL_AUDIT": "1"}, expect_rc=0, timeout=1800)
        write_json(pins_full_path, saved_pins)
        check("pins_restored_after_real_audit_from_first_pair_scope",
              sha(pins_full_path) == saved_pins_sha,
              {"sha": sha(pins_full_path), "expected": saved_pins_sha})
        real_dir = ROOT / "audit" / "test-job-27-audit-real"
        real_doc = read_json(real_dir / "out" / "audit_records.json") if (real_dir / "out" / "audit_records.json").is_file() else None
        real_fits = (real_doc or {}).get("audit_fits", {})
        check("audit_real_harness_one_start_complete",
              real_doc is not None and real_doc.get("status") == "COMPLETE"
              and len(real_doc.get("starts", [])) == 1
              and len(real_doc.get("campaigns", [])) == 2
              and real_fits.get("planned") == 30 and real_fits.get("used") == 30
              and real_fits.get("started_this_run") == 30
              and all(c.get("status") == "COMPLETE" for c in real_doc.get("campaigns", [])),
              {"status": (real_doc or {}).get("status"),
               "audit_fits": real_fits,
               "starts": len((real_doc or {}).get("starts", [])),
               "campaigns": len((real_doc or {}).get("campaigns", [])),
               "stderr_tail": (p_real.stdout + p_real.stderr)[-500:]})
        RESULT["real_harness_audit"] = {
            "status": (real_doc or {}).get("status"),
            "fits_used": real_fits.get("used"),
            "fits_planned": real_fits.get("planned"),
            "starts": len((real_doc or {}).get("starts", [])),
            "campaigns": len((real_doc or {}).get("campaigns", [])),
            "cpu_hours": (real_doc or {}).get("audit_cpu", {}).get("used_child_cpu_seconds"),
        }
        RESULT["test_pins_scenarios"] = {
            "full_initial_sha256": pins_full_sha,
            "full_limit5_sha256": pins_full_limit5_sha,
            "full_limit60_sha256": pins_full_limit60_sha,
            "full_cpu_stop_sha256": pins_full_cpu_stop_sha,
            "full_repeat_fits_refused_sha256": pins_full_repeat_fits_refused_sha,
            "full_repeat_state_admitted_sha256": pins_full_repeat_state_sha,
            "full_second_repeat_refused_sha256": pins_full_second_repeat_sha,
            "full_repeat_admitted_sha256": pins_full_repeat_admitted_sha,
            "full_repeat_cpu_refused_sha256": pins_full_repeat_cpu_refused_sha,
            "note": "test pins only; limits varied to exercise Local-21 initial refusal, exact-plan completion, CPU-budget interruption, and interrupted-repeat admission; real root pins remain ceiling 2240/40 (plan 1680/30)",
        }

        # ------------------------------------------------------------ 7 blinded summary
        summary_path = ROOT / "summary.json"
        audit_plan_path = admitted_dir / "audit-plan.json"
        constants_path = ROOT / "src" / "docs/r1/reports/d3_g2_20261127/d3_constants.json"
        constants_sha = base_pins["d3"]["constants"]["sha256"]
        audit_seal_path = admitted_dir / "audit-seal.json"
        check("audit_seal_written", audit_seal_path.is_file(),
              str(audit_seal_path))
        pub_seal_rel = "reports/20261217-30-rehearsal/audit-seal.json"
        pub_seal_dest = publication_repo / pub_seal_rel
        pub_seal_dest.parent.mkdir(parents=True, exist_ok=True)
        if audit_seal_path.is_file():
            shutil.copy2(audit_seal_path, pub_seal_dest)
            subprocess.run(["git", "-C", str(publication_repo), "add", pub_seal_rel], check=True)
            subprocess.run(["git", "-C", str(publication_repo), "commit", "-q", "-m",
                            "publish audit seal for rehearsal"], check=True)
            SEAL_COMMIT = subprocess.check_output(
                ["git", "-C", str(publication_repo), "rev-parse", "HEAD"], text=True).strip()
            subprocess.run(["git", "-C", str(publication_repo), "push", "-q", str(publication_bare),
                            "coordinator:refs/heads/coord/coordinator"], check=True)
        else:
            SEAL_COMMIT = "0" * 40
        p8 = run_script("07_summary", ROOT / "scripts" / "run_blinded_summary.sh",
                        ["test-job-23-summary-01",
                         "--audit-seal-commit", f"{SEAL_COMMIT}:{pub_seal_rel}",
                         "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                         "--audits", audit_records_path,
                         "--audit-sums", admitted_dir / "out" / "SHA256SUMS",
                         "--roster", roster_path,
                         "--plan", audit_plan_path,
                         "--plan-sha256", sha(audit_plan_path),
                         "--constants", constants_path,
                         "--constants-sha256", constants_sha,
                         "--pins", pins_full_path,
                         "--out", summary_path], expect_rc=0)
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
              {"proposer", "sidecar", "watchdog", "backstop"} <= stop_services and len(stop_files) >= 8,
              {"stop_files": len(stop_files), "services": sorted(stop_services)})

        # ------------------------------------------------------------ 9 planted descendant child (watchdog KILL)
        import importlib.util
        aj_spec = importlib.util.spec_from_file_location("a4_job_test_mod", ROOT / "a4_job.py")
        aj_mod = importlib.util.module_from_spec(aj_spec)
        aj_spec.loader.exec_module(aj_mod)
        used_before9 = aj_mod._used_pair_hours()
        desc_margin = 20.0
        pins_doc = read_json(pins_full_path)
        pins_doc["limits"]["pair_hours_first"] = float(used_before9) + (desc_margin + 6.0) / 3600.0
        pins_doc["limits"]["pair_hours_retry"] = 1e-9
        write_json(pins_full_path, pins_doc)
        desc_env = {"A4_WATCHDOG_MARGIN_SECONDS": str(desc_margin),
                    "A4_WATCHDOG_GRACE_SECONDS": "0.5",
                    "A4_WATCHDOG_SERVICE_GRACE_SECONDS": "0.5",
                    "A4_WATCHDOG_JOB_KILL_WAIT_SECONDS": "0.2",
                    "A4_WATCHDOG_SERVICE_KILL_WAIT_SECONDS": "0.2",
                    "A4_WATCHDOG_COPY_TIMEOUT_SECONDS": "1.0"}
        run_script("09a_start_services_descendant", ROOT / "scripts" / "start_services.sh", [],
                   env_extra=desc_env, expect_rc=0)
        p9 = run_script("09b_descendant_hang", ROOT / "scripts" / "start_continuation.sh",
                        ["test-job-27-descendant"],
                        env_extra={**desc_env, "A4_TEST_DESCENDANT_HANG": "1"},
                        expect_rc=None, timeout=180)
        limit_path9 = ROOT / "pair-hours-limit.json"
        wait_deadline = time.monotonic() + 45.0
        while time.monotonic() < wait_deadline and not limit_path9.is_file():
            time.sleep(0.2)
        planted9 = read_json(ROOT / "planted-descendant.json") if (ROOT / "planted-descendant.json").is_file() else None
        limit_doc9 = read_json(limit_path9) if limit_path9.is_file() else None
        jobs9 = (limit_doc9 or {}).get("running_jobs", [])
        actions9 = jobs9[0].get("actions", []) if jobs9 else []
        def proc_alive9(pid):
            try:
                stat = Path(f"/proc/{pid}/stat").read_text()
                rest = stat[stat.rindex(")") + 2:].split()
                return rest[0] not in ("Z", "X")
            except Exception:
                return False
        check("planted_descendant_limit_enforced",
              planted9 is not None and limit_doc9 is not None
              and limit_doc9.get("status") == "limit_enforced"
              and len(jobs9) == 1
              and "TERM_wrapper" in actions9
              and "KILL_wrapper_after_grace" in actions9
              and any(a.startswith("KILL_descendant:") for a in actions9)
              and jobs9[0].get("wrapper_gone") is True
              and jobs9[0].get("descendants_remaining") == []
              and limit_doc9.get("job_descendants_remaining") == []
              and limit_doc9.get("services_remaining") == []
              and not proc_alive9(planted9["pid"]),
              {"rc": p9.returncode, "planted": planted9, "status": (limit_doc9 or {}).get("status"),
               "actions": actions9, "jobs": jobs9,
               "services_remaining": (limit_doc9 or {}).get("services_remaining"),
               "job_descendants_remaining": (limit_doc9 or {}).get("job_descendants_remaining"),
               "stderr_tail": (p9.stdout + p9.stderr)[-400:]})
        RESULT["descendant_case"] = {"planted": planted9, "status": (limit_doc9 or {}).get("status"),
                                     "actions": actions9, "rc": p9.returncode}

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

        # ------------------------------------------------------------ 10 resume gate >10 unverified pairs
        import importlib.util as _ilu
        aj_spec2 = _ilu.spec_from_file_location("a4_job_gate_test", ROOT / "a4_job.py")
        aj_gate = _ilu.module_from_spec(aj_spec2)
        aj_spec2.loader.exec_module(aj_gate)
        gate_root = BASE / "gate-test"
        gate_root.mkdir(exist_ok=True)
        gate_starts = []
        for i in range(11):
            cid = f"gate_task__s{14_000_000 + i}"
            gate_starts.append({"campaign_id": cid, "task": "gate_task", "start_seed": 14_000_000 + i,
                                "arm_order": ["F", "X"], "audit_seeds": [14_100_000 + 10 * i + j for j in range(10)]})
            for arm in ("F", "X"):
                adir = gate_root / "batch-output" / "attempts" / cid / arm / "attempt-01"
                adir.mkdir(parents=True, exist_ok=True)
                write_json(adir / "terminal.json", {"status": "COMPLETE", "attempt": 1,
                                                    "campaign_id": cid, "arm": arm})
        write_json(gate_root / "roster.json", {"schema": "r1_d3_seed_roster/v1", "starts": gate_starts})
        saved_gate = (aj_gate.ROOT, aj_gate.ROSTER, aj_gate.BATCH_OUT, aj_gate.DURABLE_COPY_DIR)
        try:
            aj_gate.ROOT = gate_root
            aj_gate.ROSTER = gate_root / "roster.json"
            aj_gate.BATCH_OUT = gate_root / "batch-output"
            aj_gate.DURABLE_COPY_DIR = gate_root / "durable-copy"
            gate_msg = ""
            try:
                aj_gate._require_resume_copy_gate()
            except SystemExit as exc:
                gate_msg = str(exc)
            check("resume_refused_more_than_10_unverified_pairs",
                  "11 finished pairs have no verified durable copy" in gate_msg, gate_msg)
            # mark one pair verified -> 10 unverified -> allowed
            cid0 = gate_starts[0]["campaign_id"]
            pairs_dir = gate_root / "durable-copy" / "pairs"
            pairs_dir.mkdir(parents=True, exist_ok=True)
            list_path = pairs_dir / f"{cid0}.sha256"
            list_path.write_text(("a" * 64) + "  durable-copy/pairs/placeholder\n")
            rid = {"schema": "paperb_a4_durable_copy_receipt/v1", "status": "verified",
                   "campaign_id": cid0, "armed": ["F", "X"],
                   "digest_list_sha256": sha(list_path),
                   "inventory_sha256": "b" * 64, "inventory_count": 1,
                   "file_count": 1}
            write_json(pairs_dir / f"{cid0}.json", rid)
            passed = True
            try:
                aj_gate._require_resume_copy_gate()
            except SystemExit as exc:
                passed = False
            check("resume_allowed_at_10_unverified_pairs", passed, {})
        finally:
            aj_gate.ROOT, aj_gate.ROSTER, aj_gate.BATCH_OUT, aj_gate.DURABLE_COPY_DIR = saved_gate

        # ------------------------------------------------------------ 11 root B copy, one-byte mismatch, audit/summary/publication list
        sync_info = sync_final_copy_b()
        check("copy_b_final_list_verified",
              sync_info.get("ok") is True and sync_info.get("count", 0) > 0
              and sha(ROOT / "durable-copy" / "records.sha256")
              == sha(COPY_ROOT / "durable-copy" / "records.sha256"),
              {"count": sync_info.get("count"), "list_sha256": sync_info.get("list_sha256")})
        subprocess.run(["git", "-C", str(COPY_ROOT / "src"), "remote", "set-url", "origin",
                        str(publication_bare)], check=True)
        subprocess.run(["git", "-C", str(COPY_ROOT / "src"), "update-ref", "-d",
                        "refs/remotes/origin/coord/coordinator"], check=False)
        subprocess.run(["git", "-C", str(COPY_ROOT / "src"), "fetch", "-q", "origin",
                        "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"], check=True)
        rec_lines = [l for l in (COPY_ROOT / "durable-copy" / "records.sha256").read_text().splitlines() if l.strip()]
        target_rel = rec_lines[0].split("  ", 1)[1]
        target = COPY_ROOT / target_rel
        original_bytes = target.read_bytes()
        moved = False
        try:
            shutil.move(str(ROOT), str(ROOT_SAVED))
            moved = True
            os.symlink(str(COPY_ROOT), str(ROOT))
            bad_bytes = bytearray(original_bytes)
            bad_bytes[0] ^= 0x01
            target.write_bytes(bytes(bad_bytes))
            p_bad = run_script("11a_audit_copyB_one_byte_mismatch", COPY_ROOT / "scripts" / "run_audit.sh",
                               ["test-job-30-audit-copyB-bad", "--forecast-digests-commit",
                                f"{PUB_COMMIT}:{pub_rel}"], expect_rc=None)
            check("audit_copyB_one_byte_mismatch_refused",
                  p_bad.returncode != 0
                  and "durable copy record digest differs" in (p_bad.stdout + p_bad.stderr)
                  and not (COPY_ROOT / "audit" / "test-job-30-audit-copyB-bad").exists(),
                  {"rc": p_bad.returncode, "tail": (p_bad.stdout + p_bad.stderr)[-500:]})
            target.write_bytes(original_bytes)
            write_json(COPY_ROOT / "observed.json", observed)
            p_bok = run_script("11b_audit_copyB", COPY_ROOT / "scripts" / "run_audit.sh",
                               ["test-job-30-audit-copyB", "--forecast-digests-commit",
                                f"{PUB_COMMIT}:{pub_rel}"], expect_rc=0)
            audit_b_dir = COPY_ROOT / "audit" / "test-job-30-audit-copyB"
            audit_b_rec = audit_b_dir / "out" / "audit_records.json"
            check("audit_copyB_complete_without_record_rewrite",
                  p_bok.returncode == 0 and audit_b_rec.is_file()
                  and target.read_bytes() == original_bytes,
                  {"audit_records_sha256": sha(audit_b_rec) if audit_b_rec.is_file() else None})
            seal_b_path = audit_b_dir / "audit-seal.json"
            seal_b_rel = "reports/20261217-30-rehearsal-copy-b/audit-seal.json"
            seal_b_dest = publication_repo / seal_b_rel
            seal_b_dest.parent.mkdir(parents=True, exist_ok=True)
            if seal_b_path.is_file():
                shutil.copy2(seal_b_path, seal_b_dest)
                subprocess.run(["git", "-C", str(publication_repo), "add", seal_b_rel], check=True)
                subprocess.run(["git", "-C", str(publication_repo), "commit", "-q", "-m",
                                "publish copy-B audit seal for rehearsal"], check=True)
                SEAL_B_COMMIT = subprocess.check_output(
                    ["git", "-C", str(publication_repo), "rev-parse", "HEAD"], text=True).strip()
                subprocess.run(["git", "-C", str(publication_repo), "push", "-q", str(publication_bare),
                                "coordinator:refs/heads/coord/coordinator"], check=True)
                subprocess.run(["git", "-C", str(COPY_ROOT / "src"), "fetch", "-q", "origin",
                                "refs/heads/coord/coordinator:refs/remotes/origin/coord/coordinator"], check=True)
            else:
                SEAL_B_COMMIT = "0" * 40
            summary_b = COPY_ROOT / "summary.json"
            p_sumb = run_script("11c_summary_copyB", COPY_ROOT / "scripts" / "run_blinded_summary.sh",
                                ["test-job-30-summary-copyB",
                                 "--audit-seal-commit", f"{SEAL_B_COMMIT}:{seal_b_rel}",
                                 "--forecast-digests-commit", f"{PUB_COMMIT}:{pub_rel}",
                                 "--audits", audit_b_rec,
                                 "--audit-sums", audit_b_dir / "out" / "SHA256SUMS",
                                 "--roster", COPY_ROOT / "roster.json",
                                 "--plan", audit_b_dir / "audit-plan.json",
                                 "--plan-sha256", sha(audit_b_dir / "audit-plan.json"),
                                 "--constants", COPY_ROOT / "src" / "docs/r1/reports/d3_g2_20261127/d3_constants.json",
                                 "--constants-sha256", base_pins["d3"]["constants"]["sha256"],
                                 "--pins", COPY_ROOT / "pins-full.json",
                                 "--out", summary_b], expect_rc=0)
            sum_doc_b = read_json(summary_b) if summary_b.is_file() else None
            check("summary_copyB_works_from_another_path",
                  p_sumb.returncode == 0 and sum_doc_b is not None
                  and sum_doc_b.get("status") in ("DEGENERATE", "MISSING"),
                  {"status": sum_doc_b.get("status") if sum_doc_b else None})
            pub_b = COPY_ROOT / "publication-list.json"
            p_pubb = run_script("11d_publication_list_copyB", COPY_ROOT / "scripts" / "make_publication_list.sh",
                                ["test-job-30-publication-copyB", "--out", pub_b,
                                 "--summary", summary_b], expect_rc=0)
            pub_doc_b = read_json(pub_b) if pub_b.is_file() else None
            check("publication_list_copyB_works_from_another_path",
                  p_pubb.returncode == 0 and pub_doc_b is not None
                  and pub_doc_b.get("root") == str(COPY_ROOT)
                  and all((COPY_ROOT / e["relative"]).exists() for e in pub_doc_b.get("entries", [])),
                  {"root": pub_doc_b.get("root") if pub_doc_b else None,
                   "entries": pub_doc_b.get("entry_count") if pub_doc_b else None})
            RESULT["copy_b_case"] = {
                "target_rel": target_rel,
                "bad_tail": (p_bad.stdout + p_bad.stderr)[-300:],
                "audit_rc": p_bok.returncode,
                "summary_status": sum_doc_b.get("status") if sum_doc_b else None,
                "publication_entries": pub_doc_b.get("entry_count") if pub_doc_b else None,
            }
        finally:
            if os.path.islink(ROOT):
                os.unlink(ROOT)
            if moved and ROOT_SAVED.exists():
                shutil.move(str(ROOT_SAVED), str(ROOT))

        # ------------------------------------------------------------ 12 real-manager/client usage and replaced parts
        usage_rows = []
        usage_file = ROOT / "shim_usage.jsonl"
        if usage_file.is_file():
            for line in usage_file.read_text().splitlines():
                if line.strip():
                    try:
                        usage_rows.append(json.loads(line))
                    except ValueError:
                        pass
        real_campaigns = [r for r in usage_rows
                          if r.get("kind") == "campaign"
                          and r.get("manager") == "real_langgraph_manager_client"]
        scripted_campaigns = [r for r in usage_rows
                              if r.get("kind") == "campaign"
                              and r.get("manager") == "scripted_random_manager"]
        real_audits = [r for r in usage_rows
                       if r.get("kind") == "audit"
                       and r.get("audit_runner") == "real_harness_runner"]
        fake_audits = [r for r in usage_rows
                       if r.get("kind") == "audit"
                       and r.get("audit_runner") == "scripted_fake_audit_runner"]
        log_rows = []
        if proposer_log.is_file():
            for line in proposer_log.read_text().splitlines():
                if line.strip():
                    try:
                        log_rows.append(json.loads(line))
                    except ValueError:
                        pass
        post_statuses = [r.get("status") for r in log_rows]
        check("real_manager_client_campaigns_used",
              len(real_campaigns) >= 2
              and any(r.get("arm") == "F" for r in real_campaigns)
              and any(r.get("arm") == "X" for r in real_campaigns)
              and any(r.get("client") == "real_langchain_openai_client" for r in real_campaigns),
              {"real_campaigns": real_campaigns, "scripted_campaigns": scripted_campaigns})
        check("real_manager_client_http_posts_observed",
              len(log_rows) > 0 and post_statuses.count(500) == 1
              and post_statuses.count(200) == len(log_rows) - 1,
              {"posts": len(log_rows), "status_counts": {str(s): post_statuses.count(s)
                                                         for s in sorted(set(post_statuses))}})
        check("real_audit_worker_used_for_one_start",
              len(real_audits) >= 1
              and "audit_real_harness_one_start_complete" in RESULT["checks"],
              {"real_audits": real_audits, "fake_audits": len(fake_audits)})
        all_names = sorted(RESULT["checks"])
        static_only = {
            "wrapper_prod_allowlist_exact", "wrapper_wrong_root_refused",
            "start_services_model_path_local", "start_services_clientdeps_check_present",
            "test_src_head_matches_real_root", "test_src_clean",
            "launch_wrapper_digest_kept", "lease_runner_digest_staged", "stage_files_staged",
            "clientdeps_folder_and_digest_list", "test_roster_no_real_seed",
            "test_pins_load", "dryruns_counts_and_common_digests",
            "publication_commit_prepared", "pair_first_action_decision_change_passes",
            "no_real_roster_seed_used",
        }
        runtime_checks = [n for n in all_names if n not in static_only]
        scripted_campaign_checks = [
            "01_first_pair_returncode", "second_campaign_service_loss_retry",
            "first_pair_attempt_layout", "first_pair_batch_result",
            "04_continuation_returncode", "continuation_four_campaigns",
            "continuation_lost_proposer_one_retry", "continuation_noop_edit_precondition",
            "continuation_inactive_key_openml_skip",
        ]
        scripted_campaign_checks = [n for n in scripted_campaign_checks if n in RESULT["checks"]]
        fake_audit_checks = [n for n in all_names
                             if n.startswith("06") and n != "audit_real_harness_one_start_complete"]
        fake_audit_checks = [n for n in fake_audit_checks if n not in {
            "observed_restored_after_audit_exact", "observed_restored_after_audit_interrupt",
            "observed_restored_after_audit_repeat"}]
        RESULT["rehearsal_parts"] = {
            "real_manager_and_client_loopback": {
                "used": True,
                "campaigns": real_campaigns,
                "http_posts": len(log_rows),
                "http_status_counts": {str(s): post_statuses.count(s)
                                       for s in sorted(set(post_statuses))},
                "note": "real A._manager + real langchain_openai client against loopback_proposer "
                        "wherever no scripted proposal was needed (clean F/X and limit/pair cases)",
            },
            "real_audit_worker": {
                "used": True,
                "checks": ["audit_real_harness_one_start_complete"],
                "runs": real_audits,
                "note": "one start audited by the real harness_runner",
            },
            "replaced_parts": {
                "scripted_manager_for_planted_proposals": {
                    "campaigns": scripted_campaigns,
                    "checks_using_scripted_proposal_cases": scripted_campaign_checks,
                },
                "scripted_config_metric_worker": {
                    "used_in_campaign_checks": runtime_checks,
                    "note": "all campaign checks use SeededConfigMetricWorker/OpenMLConfigMetricWorker, not LocalWorker",
                },
                "fake_audit_runner": {
                    "checks": fake_audit_checks,
                    "runs": len(fake_audits),
                    "note": "all audit checks except the real harness one start use the deterministic fake audit runner",
                },
                "loopback_proposer_stub_sidecar_fake_nvidia_smi": {
                    "checks": runtime_checks,
                    "note": "loopback_proposer stands in for llama-server/Gemma, stub_sidecar uses FakeLoader, fake nvidia-smi reports L40S memory",
                },
            },
            "checks_with_any_replaced_part": runtime_checks,
        }
        RESULT["shim_usage"] = {
            "campaign_rows": len([r for r in usage_rows if r.get("kind") == "campaign"]),
            "audit_rows": len([r for r in usage_rows if r.get("kind") == "audit"]),
            "real_manager_campaigns": len(real_campaigns),
            "scripted_manager_campaigns": len(scripted_campaigns),
            "real_audit_runs": len(real_audits),
            "fake_audit_runs": len(fake_audits),
            "proposer_posts": len(log_rows),
            "proposer_statuses": {str(s): post_statuses.count(s) for s in sorted(set(post_statuses))},
        }
        # ------------------------------------------------------------ 8 addendum 4: point 3 and point 4 plants
        # Run the new audit gate (complete and incomplete cases) and the tri-state /proc
        # plants against the completed rehearsal root and the staged scripts.  These tests
        # use synthetic fixtures only; no production root is read or written.
        tests_dir = Path(__file__).resolve().parent / "tests"
        add4_plant_env = os.environ.copy()
        add4_plant_env.update({
            "AR_HARNESS_ROOT": str(HARNESS),
            "PYTHONDONTWRITEBYTECODE": "1",
            "A4_P3_SRC_ROOT": str(ROOT),
            "A4_P3_STAGE_SRC": str(ROOT / "src"),
            "A4_P3_STAGE_SCRIPTS": str(ROOT / "scripts"),
            "A4_P4B_STAGE_SCRIPTS": str(ROOT / "scripts"),
        })
        add4_plant_env.pop("PYTHONPATH", None)
        for label, script_name, work_name in (
                ("p3", "p3_test.py", "add4-p3"),
                ("p4b", "p4b_test.py", "add4-p4b"),
                ("p3gate", "p3_gate48_test.py", "add48-p3gate")):
            work = BASE / work_name
            result_json = work / "result.json"
            if work.exists():
                shutil.rmtree(work)
            work.mkdir(parents=True, exist_ok=True)
            penv = dict(add4_plant_env)
            penv["A4_TEST_RESULT_JSON"] = str(result_json)
            cmd = [PY, "-B", str(tests_dir / script_name), str(STAGE), str(work), "after"]
            log(f"RUN add4_{label}: {cmd}")
            pp = subprocess.run(cmd, env=penv, capture_output=True, text=True, timeout=2400)
            (OUT / f"add4_{label}.out").write_text(pp.stdout)
            (OUT / f"add4_{label}.err").write_text(pp.stderr)
            write_json(OUT / f"add4_{label}.rc.json", {"cmd": cmd, "rc": pp.returncode})
            doc = read_json(result_json) if result_json.is_file() else {}
            if result_json.is_file():
                shutil.copy2(result_json, OUT / f"add4_{label}_result.json")
            for cname, cval in sorted((doc.get("checks") or {}).items()):
                key = f"add4_{label}_{cname}"
                RESULT["checks"][key] = cval
                if not cval.get("ok"):
                    RESULT["failures"].append(key)
            ok_suite = bool(doc.get("ok")) and pp.returncode == 0
            RESULT["add4_plant_suites"] = RESULT.get("add4_plant_suites", {})
            RESULT["add4_plant_suites"][label] = {
                "ok": ok_suite,
                "rc": pp.returncode,
                "checks": len(doc.get("checks") or {}),
                "result_sha256": sha(result_json) if result_json.is_file() else None,
                "stderr_tail": pp.stderr[-400:],
            }
            check(f"add4_{label}_plants_pass", ok_suite,
                  {"rc": pp.returncode, "checks": len(doc.get("checks") or {}),
                   "failures": [k for k, v in (doc.get("checks") or {}).items() if not v.get("ok")],
                   "stderr_tail": pp.stderr[-400:]})
    finally:
        try:
            if (ROOT / "scripts" / "stop_services.sh").is_file():
                subprocess.run(["bash", str(ROOT / "scripts" / "stop_services.sh")],
                               env=base_env(), capture_output=True, text=True, timeout=60)
        except Exception:
            pass
        try:
            planted_path = ROOT / "planted-descendant.json"
            if planted_path.is_file():
                planted_doc = read_json(planted_path)
                pid = int(planted_doc.get("pid", 0) or 0)
                if pid > 0:
                    try:
                        os.kill(pid, signal.SIGKILL)
                    except OSError:
                        pass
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
