"""§4A pins packet step 6: one bounded services A/A and T0 worker configuration check (tier 2).

Starts the pinned L40S proposer (GPU0) and A5 sidecar (GPU1) under the 23,608 / 11,390 MiB
free-memory floors, runs the driver's own health/process/digest checks, sends one synthetic
campaign prompt three times and compares the returned texts, runs one T0 worker configuration
(digits_mlp, engineering seed 999) twice on fresh copies and compares metrics, then stops both
services. No campaign, roster seed, study prompt, model scoring or protected input.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = "1"  # sidecar on L40S 1; proposer subprocess overrides to 0
for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
    os.environ.pop(k, None)
os.environ["no_proxy"] = "127.0.0.1,localhost"

ROOT = Path("/tmp/pbc-20261216-15-a4-pins")
SRC = ROOT / "src"
HARNESS = ROOT / "harness"
OUT = ROOT / "services"
PINS = ROOT / "pins-full.json"
ENGINEERING_SEED = 999
SYNTHETIC_PROMPT = (
    "SYNTHETIC ENGINEERING CHECK (not a study prompt, not a task instance). "
    "Reply with exactly four characters: OK1"
)


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def snapshot(name):
    gpu = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used,memory.free,driver_version",
         "--format=csv,noheader"]).decode()
    apps = subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
         "--format=csv,noheader"]).decode()
    text = "host=" + subprocess.check_output(["hostname"]).decode().strip() + " utc=" + iso_now() + "\n" + gpu + apps
    (OUT / name).write_text(text)
    return text


def gpu_free_mib():
    out = {}
    text = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=uuid,memory.free", "--format=csv,noheader,nounits"]).decode()
    for line in text.splitlines():
        if line.strip():
            u, v = [x.strip() for x in line.split(",")[:2]]
            out[u] = float(v)
    return out


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True) + "\n")


class NoFallback:
    version = "no-fallback"
    digest = "no-fallback"

    def forecast(self, row):
        raise RuntimeError("sidecar fallback is forbidden in this engineering check")


def main():
    OUT.mkdir(parents=True, exist_ok=False)
    started = time.time()
    result = {
        "task": "compute/20261216-15", "step": "services A/A and T0 worker configuration check",
        "tier": 2, "engineering": True, "started_utc": iso_now(), "status": "STARTED",
        "pins_path": str(PINS), "pins_sha256": sha256_file(PINS),
        "engineering_seed": ENGINEERING_SEED, "synthetic_prompt": SYNTHETIC_PROMPT,
        "synthetic_prompt_sha256": sha256_bytes(SYNTHETIC_PROMPT.encode()),
    }
    write_json(OUT / "result.json", result)
    sys.path.insert(0, str(SRC))
    sys.path.insert(0, str(HARNESS / "src"))
    proc = None
    logf = None
    sidecar = None
    try:
        snapshot("before.txt")
        free = gpu_free_mib()
        from r1.c3 import a4_pilot_batch as PB
        pins, pins_dir, pins_sha = PB.load_pins(PINS)
        code = str(pins["code_commit"])
        harness_commit = str(pins["d3"]["harness_commit"])
        PB.verify_checkout(pins["repo_root"], code)
        PB.verify_harness(pins["harness_root"], harness_commit)
        result["checkout"] = {"repo_root": pins["repo_root"], "code_commit": code,
                              "harness_root": pins["harness_root"], "harness_commit": harness_commit}
        proposer_uuid = str(pins["memory"]["proposer_gpu_uuid"])
        sidecar_uuid = str(pins["memory"]["sidecar_gpu_uuid"])
        p_floor = float(pins["memory"]["proposer_min_free_mib"])
        s_floor = float(pins["memory"]["sidecar_min_free_mib"])
        before_free = {"proposer": free.get(proposer_uuid), "sidecar": free.get(sidecar_uuid)}
        result["before_free_mib"] = before_free
        result["floors_mib"] = {"proposer": p_floor, "sidecar": s_floor}
        if before_free["proposer"] is None or before_free["sidecar"] is None:
            raise RuntimeError("pinned GPU UUID missing from nvidia-smi free memory")
        if before_free["proposer"] < p_floor or before_free["sidecar"] < s_floor:
            raise RuntimeError(f"service-start floor not met: before={before_free} floors={{'proposer': {p_floor}, 'sidecar': {s_floor}}}")
        print("FLOORS_OK", json.dumps(before_free), flush=True)

        # --- start sidecar on GPU1 (port 18088) ---
        from r1.c3 import d3c_sidecar as C
        t0 = time.perf_counter()
        dep = C.bind_d3c_a5(
            record_path=SRC / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
            record_sha256="4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",
            artifacts=Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts"),
            base=Path("/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base"),
            host_config=SRC / "r1/scripts/configs/trackp_ada_v1.json",
            manifest_path=SRC / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
        )
        t1 = time.perf_counter()
        sidecar = C.serve(dep)
        t2 = time.perf_counter()
        url = sidecar.start("127.0.0.1", 18088)
        health = C.check_health(dep, url)
        result["sidecar"] = {
            "url": url, "health": health, "deployment_digest": dep.digest, "deployment_version": dep.version,
            "bind_s": t1 - t0, "serve_object_s": t2 - t1, "load_s": time.perf_counter() - t2,
            "pid": os.getpid(), "gpu": "L40S 1",
        }
        if url != str(pins["a4_pins"]["sidecar"]["url"]):
            raise RuntimeError(f"sidecar url {url} differs from pinned {pins['a4_pins']['sidecar']['url']}")
        print("SIDECAR_OK", json.dumps(result["sidecar"], default=str), flush=True)
        snapshot("sidecar_loaded.txt")

        # --- start proposer llama-server on GPU0 (port 18087) ---
        cmd = [str(x) for x in pins["d3"]["route"]["server_argv"]]
        if "--port" not in cmd or cmd[cmd.index("--port") + 1] != "18087":
            raise RuntimeError("pinned proposer argv is not on port 18087")
        (OUT / "proposer.argv.json").write_text(json.dumps(cmd, indent=1) + "\n")
        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = "0"
        env["OMP_NUM_THREADS"] = "16"
        for k in list(env):
            if k.startswith("LLAMA_ARG_") or k == "LLAMA_API_KEY":
                env.pop(k, None)
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        logf = (OUT / "llama-server.log").open("w")
        tp = time.perf_counter()
        proc = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, env=env, cwd=str(OUT))
        (OUT / "server.pid").write_text(str(proc.pid) + "\n")
        ready = False
        deadline = time.time() + 600
        while time.time() < deadline:
            try:
                with opener.open("http://127.0.0.1:18087/health", timeout=3) as r:
                    if r.status == 200:
                        ready = True
                        break
            except Exception:
                pass
            if proc.poll() is not None:
                break
            time.sleep(1)
        if not ready:
            raise RuntimeError("proposer llama-server did not become ready")
        result["proposer"] = {"pid": proc.pid, "load_s": time.perf_counter() - tp, "gpu": "L40S 0",
                              "argv": cmd}
        print("PROPOSER_OK", json.dumps({"pid": proc.pid, "load_s": result["proposer"]["load_s"]}), flush=True)
        snapshot("both_loaded.txt")

        # --- driver's own health, process and digest checks ---
        td = time.perf_counter()
        digest_cache = {}
        first = PB.verify_runtime_digests(pins, digest_cache=digest_cache)
        second = PB.verify_runtime_digests(pins, digest_cache=digest_cache)
        result["driver_checks"] = {
            "elapsed_s": time.perf_counter() - td,
            "first": first, "second_hashes_cached": second["proposer"]["hashes_cached"],
            "expected_sidecar_digest": pins["a4_pins"]["sidecar"]["expected_digest"],
            "sidecar_health_url": pins["runtime"]["sidecar_health_url"],
            "proposer_health_url": PB._proposer_health_url(pins),
            "process_probe_pid": first["proposer"]["pid"],
        }
        print("DRIVER_CHECKS_OK", json.dumps(result["driver_checks"], default=str), flush=True)

        # --- synthetic campaign prompt three times (A/A) ---
        messages = [
            {"role": "system", "content": "You are an automated research proposer in a synthetic engineering check."},
            {"role": "user", "content": SYNTHETIC_PROMPT},
        ]
        aa = []
        for i in range(3):
            body = {"model": "gemma4_31b", "messages": messages, "max_tokens": 32,
                    "temperature": 0, "seed": 0, "cache_prompt": False}
            t = time.perf_counter()
            req = urllib.request.Request(
                "http://127.0.0.1:18087/v1/chat/completions",
                data=json.dumps(body).encode(), headers={"Content-Type": "application/json"}, method="POST")
            with opener.open(req, timeout=600) as r:
                resp = json.loads(r.read().decode())
            wall = time.perf_counter() - t
            choice = (resp.get("choices") or [{}])[0]
            text = ((choice.get("message") or {}).get("content") or "")
            aa.append({
                "call": i + 1, "wall_s": wall, "text": text, "text_sha256": sha256_bytes(text.encode()),
                "finish_reason": choice.get("finish_reason"), "usage": resp.get("usage"),
                "timings": resp.get("timings"),
            })
            print("AA_CALL", json.dumps({"call": i + 1, "text": text, "sha256": aa[-1]["text_sha256"]}), flush=True)
        texts = [x["text"] for x in aa]
        result["aa"] = {
            "calls": aa, "distinct_texts": len(set(texts)), "all_equal": len(set(texts)) == 1,
            "texts_sha256": [x["text_sha256"] for x in aa],
        }

        # --- one T0 worker configuration twice with the same engineering seed ---
        from autoresearch.nodes.registry import load_registered_node
        from autoresearch.worker.local_worker import LocalWorker
        from autoresearch.manager.base import ManagerProposal
        spec = load_registered_node("digits_mlp", repo_root=HARNESS)
        runs = []
        for k in (1, 2):
            work = OUT / f"t0-worker-run{k}"
            work.mkdir(parents=False, exist_ok=False)
            node_dir = work / "node"
            shutil.copytree(HARNESS / "nodes" / "digits_mlp", node_dir,
                            ignore=shutil.ignore_patterns("__pycache__", ".autoresearch_artifacts"))
            proposal = ManagerProposal(
                manager_mode="e1_pilot", proposal_summary="no edit", proposal_rationale="",
                target_files=spec.editable_paths,
                objective="Run the current configuration; no change.")
            worker = LocalWorker(node_root=node_dir, artifact_dir=work / "art", timeout_seconds=600)
            tw = time.perf_counter()
            res = worker.run_trial_at_seed(proposal, spec, 1,
                                           train_seed=ENGINEERING_SEED, split_seed=ENGINEERING_SEED)
            wall = time.perf_counter() - tw
            metric = res.parsed_metrics.get(spec.metric_name) if res.success else None
            log_path = Path(res.raw_log_ref) if res.raw_log_ref else None
            runs.append({
                "run": k, "node": "digits_mlp", "config": "default", "train_seed": ENGINEERING_SEED,
                "split_seed": ENGINEERING_SEED, "success": bool(res.success),
                "failure": res.failure_message, "metric_name": spec.metric_name, "metric": metric,
                "parsed_metrics": dict(res.parsed_metrics), "wall_seconds": wall,
                "changed_files": list(res.changed_files),
                "log_sha256": sha256_file(log_path) if log_path and log_path.is_file() else None,
            })
            print("T0_WORKER_RUN", json.dumps(runs[-1]), flush=True)
        result["t0_worker"] = {
            "runs": runs,
            "metrics_equal": runs[0]["metric"] == runs[1]["metric"] and runs[0]["metric"] is not None,
            "success_equal": runs[0]["success"] == runs[1]["success"] == True,
            "log_sha256_equal": runs[0]["log_sha256"] == runs[1]["log_sha256"],
        }
        result["status"] = "DONE"
        return 0
    except BaseException as exc:
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        print(json.dumps({"status": "FAILED", "error": result["error"]}), flush=True)
        return 1
    finally:
        try:
            if sidecar is not None:
                sidecar.stop()
        except Exception:
            pass
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=30)
            except Exception:
                try:
                    proc.kill()
                    proc.wait(timeout=10)
                except Exception:
                    pass
        try:
            if logf is not None:
                logf.close()
        except Exception:
            pass
        time.sleep(2)
        try:
            snapshot("after_stop.txt")
        except Exception:
            pass
        result["ended_utc"] = iso_now()
        result["wall_seconds"] = time.time() - started
        result["pair_hours"] = result["wall_seconds"] / 3600.0
        result["own_proposer_pid"] = proc.pid if proc is not None else None
        result["own_sidecar_pid"] = os.getpid() if sidecar is not None else None
        write_json(OUT / "result.json", result)
        print("RESULT_STATUS", result["status"], "wall_s", round(result["wall_seconds"], 3), flush=True)


if __name__ == "__main__":
    rc = main()
    out = Path("/tmp/pbc-20261216-15-a4-pins/services")
    (out / "STATUS").write_text(f"services_aa_t0_rc={rc} utc={iso_now()}\n")
    subprocess.run("cd '%s' && find . -maxdepth 2 -type f ! -name SHA256SUMS -printf '%%P\\n' | sort | xargs -r sha256sum > SHA256SUMS" % out,
                   shell=True, check=False)
    raise SystemExit(rc)
