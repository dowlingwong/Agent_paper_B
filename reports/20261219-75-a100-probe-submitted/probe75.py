#!/usr/bin/env python3
"""compute/20261219-75: isolated A100 single-card dual-service synthetic probe (engineering only)."""
from __future__ import annotations
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

IWD = Path(__file__).resolve().parent
JOB_KEY = "pbc-20261219-75-a100-probe"
TASK = "compute/20261219-75"
IMAGE_DIGEST = "ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949"
GEMMA_NAME = "google_gemma-4-31B-it-Q4_K_M.gguf"
GEMMA_SHA = "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75"
QWEN_DIR_NAME = "qwen3.5-4b-base"
QWEN_FILES = {
    ".gitattributes": "34448b82c17d60fec9b65b1f093c115ddbaadc04beb1b0140b6bfed2e012a930",
    "LICENSE": "50cbab8a892c5f2993b8c7351a99182507472def3b1374558308605d99b86b32",
    "README.md": "76ead24ea3de5a52610c755ffa0b6e7cb51e3c413f124a3776bc6f16b694474e",
    "config.json": "ddc63e1c717afa86c865bb5e01313d89d72bb53b97ad4a8a03ba8510c0621670",
    "merges.txt": "a9d356d7bdf1ef4949e3e748e95b8e10ad9d4e2e838eddc38a0a7b6b94d1db8d",
    "model.safetensors-00001-of-00002.safetensors": "df547074dce70532a0493e5433152bd17a65efb89088cfabc2e7e2371a93d712",
    "model.safetensors-00002-of-00002.safetensors": "590fbaac095dd31db886c322d9d2f7df47777966391acf306ddddc3e4e3a15ef",
    "model.safetensors.index.json": "eae340074abb0a5f31a6621f7ae8e8248a7c1790df04a722c4e4b70c2a6d1dbb",
    "preprocessor_config.json": "27225450ac9c6529872ee1924fcb0962ff5634834f817040f444118116f4e516",
    "tokenizer.json": "fe000e3ed39ed12b8d2481d527d44f93c65d37e87645d2dcc80d1bf9d50d2927",
    "tokenizer_config.json": "3891e840d7dc5fca0af33d3a25083a735e36fe06214e3f707024820cb6b9f89c",
    "video_preprocessor_config.json": "d039cd7d88b3502a99edd455496b75b44ecf7dd3b3669748bafac37e6cecc085",
    "vocab.json": "ce99b4cb2983d118806ce0a8b777a35b093e2000a503ebde25853284c9dfa003",
}
SIDECAR_DIGEST = "a27ed3f1cd136a8aaef6104f84d40c39defa7ecee3138b7b3a75a00c14caea0e"
SIDECAR_PORT = 18088
PROPOSER_PORT = 18087
CLK_TCK = os.sysconf("SC_CLK_TCK")
T0 = time.time()


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log(msg):
    print(f"[{utc()}] {msg}", flush=True)


def sha256_file(path: Path, chunk=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            b = fh.read(chunk)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


def run(cmd, timeout=60, env=None):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=env)
        return {"cmd": cmd, "rc": p.returncode, "stdout": p.stdout, "stderr": p.stderr}
    except Exception as exc:
        return {"cmd": cmd, "error": repr(exc), "rc": None, "stdout": "", "stderr": ""}


def http_json(url, payload=None, timeout=120):
    t0 = time.perf_counter()
    data = None
    headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return {"ok": True, "status": resp.status, "seconds": time.perf_counter() - t0,
                    "json": json.loads(raw.decode()), "raw_bytes": len(raw)}
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        return {"ok": False, "status": exc.code, "seconds": time.perf_counter() - t0,
                "body": raw.decode(errors="replace")[:1000], "error": f"HTTPError {exc.code}"}
    except Exception as exc:
        return {"ok": False, "status": None, "seconds": time.perf_counter() - t0, "error": repr(exc)}


def wait_health(url, pid, timeout=900, digest_expected=None):
    t0 = time.perf_counter()
    last = ""
    while time.perf_counter() - t0 < timeout:
        if pid is not None and not alive(pid):
            return {"ok": False, "seconds": time.perf_counter() - t0, "error": "process exited before health",
                    "last": last}
        r = http_json(url, timeout=3)
        if r["ok"] and r.get("json", {}).get("status") == "ok":
            j = r["json"]
            if digest_expected is not None and j.get("digest") != digest_expected:
                return {"ok": False, "seconds": time.perf_counter() - t0,
                        "error": f"health digest mismatch {j.get('digest')}", "json": j}
            return {"ok": True, "seconds": time.perf_counter() - t0, "json": j,
                    "first_http_s": r["seconds"]}
        last = r.get("error") or r.get("body") or str(r.get("status"))
        time.sleep(0.5)
    return {"ok": False, "seconds": time.perf_counter() - t0, "error": "health timeout", "last": last}


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def read_stat(pid):
    try:
        raw = Path(f"/proc/{pid}/stat").read_text()
        rp = raw.rfind(")")
        rest = raw[rp + 2:].split()
        # fields after comm: state(0) ppid(1) ... utime(11) stime(12)
        ppid = int(rest[1])
        utime = int(rest[11])
        stime = int(rest[12])
        return {"ppid": ppid, "ticks": utime + stime}
    except Exception:
        return None


def read_rss_kb(pid):
    try:
        for line in Path(f"/proc/{pid}/status").read_text().splitlines():
            if line.startswith("VmRSS:"):
                return int(line.split()[1])
    except Exception:
        pass
    return 0


def tree_pids(root_pid):
    if root_pid is None:
        return []
    stats = {}
    try:
        for p in Path("/proc").iterdir():
            if p.name.isdigit():
                s = read_stat(int(p.name))
                if s is not None:
                    stats[int(p.name)] = s
    except Exception:
        pass
    if root_pid not in stats:
        return []
    out = {root_pid}
    changed = True
    while changed:
        changed = False
        for pid, s in stats.items():
            if pid not in out and s["ppid"] in out:
                out.add(pid)
                changed = True
    return sorted(out)


def proc_metrics(root_pid):
    pids = tree_pids(root_pid)
    ticks = 0
    rss = 0
    for pid in pids:
        s = read_stat(pid)
        if s:
            ticks += s["ticks"]
        rss += read_rss_kb(pid)
    return {"pids": pids, "ticks": ticks, "rss_kb": rss}


def parse_env_devices():
    raw = os.environ.get("CUDA_VISIBLE_DEVICES") or os.environ.get("NVIDIA_VISIBLE_DEVICES") or ""
    return [x.strip() for x in raw.split(",") if x.strip()]


def gpu_snapshot(selected_uuid):
    qgpu = run(["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used,memory.free",
                "--format=csv,noheader,nounits"], timeout=15)
    gpus = []
    for line in qgpu.get("stdout", "").splitlines():
        parts = [x.strip() for x in line.split(",")]
        if len(parts) >= 6:
            try:
                gpus.append({"index": int(parts[0]), "uuid": parts[1], "name": parts[2],
                             "total_mib": int(float(parts[3])), "used_mib": int(float(parts[4])),
                             "free_mib": int(float(parts[5]))})
            except ValueError:
                pass
    qapp = run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_gpu_memory",
                "--format=csv,noheader,nounits"], timeout=15)
    apps = []
    for line in qapp.get("stdout", "").splitlines():
        parts = [x.strip() for x in line.split(",")]
        if len(parts) >= 3:
            apps.append({"pid": parts[0], "process": parts[1], "used_mib": parts[2]})
    sel = None
    for g in gpus:
        if selected_uuid and (g["uuid"] == selected_uuid or g["uuid"].startswith(selected_uuid)):
            sel = g
            break
    if sel is None and len(gpus) == 1:
        sel = gpus[0]
    if sel is None and selected_uuid and selected_uuid.isdigit():
        for g in gpus:
            if g["index"] == int(selected_uuid):
                sel = g
                break
    return {"gpus": gpus, "apps": apps, "selected": sel}


def main():
    errors = []
    result = {
        "schema": "pbc_75_a100_probe/v1",
        "task": TASK,
        "job_key": JOB_KEY,
        "started_utc": utc(),
        "hostname": os.uname().nodename,
        "image_digest": IMAGE_DIGEST,
        "argv": sys.argv,
        "cwd": str(IWD),
    }
    # ---- environment / identity ----
    result["versions_txt"] = Path("/opt/r1/VERSIONS.txt").read_text() if Path("/opt/r1/VERSIONS.txt").is_file() else None
    result["llama_cpp_commit"] = Path("/opt/r1/LLAMA_CPP_COMMIT").read_text().strip() if Path("/opt/r1/LLAMA_CPP_COMMIT").is_file() else None
    server = Path("/opt/r1/llama/bin/llama-server")
    result["server_path"] = str(server)
    result["server_sha256"] = sha256_file(server) if server.is_file() else None
    result["llama_bin"] = []
    if Path("/opt/r1/llama/bin").is_dir():
        for p in sorted(Path("/opt/r1/llama/bin").iterdir()):
            if p.is_file() or p.is_symlink():
                item = {"name": p.name, "resolved": str(p.resolve()), "size": p.stat().st_size}
                try:
                    item["sha256"] = sha256_file(p)
                except Exception as exc:
                    item["sha256_error"] = repr(exc)
                result["llama_bin"].append(item)
    result["server_version"] = run([str(server), "--version"], timeout=30)
    result["server_ldd"] = run(["ldd", str(server)], timeout=30)
    result["env"] = {k: os.environ.get(k) for k in (
        "CUDA_VISIBLE_DEVICES", "NVIDIA_VISIBLE_DEVICES", "APPTAINER_CONTAINER", "PATH",
        "LD_LIBRARY_PATH", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS")}
    job_ad = os.environ.get("_CONDOR_JOB_AD")
    if job_ad and Path(job_ad).is_file():
        keep = {}
        for line in Path(job_ad).read_text(errors="replace").splitlines():
            if any(line.startswith(k) for k in ("ContainerImage", "RequestGPUs", "RemoteJob",
                                                "RequestCpus", "RequestMemory", "RequestWallclock",
                                                "GlobalJobId", "ProbeName", "JobStartDate",
                                                "Machine", "NumJobStarts")):
                keep[line.split("=", 1)[0].strip()] = line.split("=", 1)[1].strip()
        result["job_ad"] = keep
    devices = parse_env_devices()
    selected_uuid = devices[0] if devices else None
    result["device_env"] = {"devices": devices, "selected_uuid": selected_uuid}
    result["identity_commands"] = {
        "hostname": run(["hostname", "-f"]),
        "id": run(["id"]),
        "nproc": run(["nproc"]),
        "free_g": run(["free", "-g"]),
        "df_h": run(["df", "-h", "."]),
        "nvidia_smi_before": gpu_snapshot(selected_uuid),
        "versions_head": result.get("versions_txt"),
    }

    # ---- stage model files and verify transferred bytes ----
    log("locating staged model files and verifying hashes")
    qdir = IWD / QWEN_DIR_NAME
    qdir.mkdir(exist_ok=True)
    for name in ("model.safetensors-00001-of-00002.safetensors", "model.safetensors-00002-of-00002.safetensors"):
        src = IWD / name
        dst = qdir / name
        if src.exists() and not dst.exists():
            os.replace(src, dst)
    gemma = IWD / GEMMA_NAME
    if not gemma.exists():
        alt = IWD / "models" / GEMMA_NAME
        if alt.exists():
            gemma = alt
    hashes = {"gemma": {}, "qwen": {}, "support": {}, "ok": True, "mismatches": []}
    if not gemma.exists():
        hashes["ok"] = False
        hashes["mismatches"].append("gemma missing")
        errors.append("gemma missing")
    else:
        got = sha256_file(gemma)
        hashes["gemma"] = {"path": str(gemma), "size": gemma.stat().st_size, "sha256": got,
                           "expected_sha256": GEMMA_SHA, "match": got == GEMMA_SHA}
        if got != GEMMA_SHA:
            hashes["ok"] = False
            hashes["mismatches"].append("gemma sha mismatch")
            errors.append("gemma sha mismatch")
    for name, exp in QWEN_FILES.items():
        p = qdir / name
        if not p.exists():
            hashes["qwen"][name] = {"path": str(p), "missing": True, "expected_sha256": exp}
            hashes["ok"] = False
            hashes["mismatches"].append(f"qwen missing {name}")
            continue
        got = sha256_file(p)
        hashes["qwen"][name] = {"path": str(p), "size": p.stat().st_size, "sha256": got,
                                "expected_sha256": exp, "match": got == exp}
        if got != exp:
            hashes["ok"] = False
            hashes["mismatches"].append(f"qwen sha mismatch {name}")
    extra_qwen = sorted(set(x.name for x in qdir.iterdir()) - set(QWEN_FILES))
    hashes["qwen_extra_files"] = extra_qwen
    if extra_qwen:
        hashes["ok"] = False
        hashes["mismatches"].append(f"unexpected qwen files: {extra_qwen}")
    for rel in ("src/r1/c3/d3c_sidecar.py", "src/r1/c3/d3c_features.py", "src/r1/c3/d3_sidecar.py",
                "src/r1/c3/serve.py", "src/r1/c3/d3/learned.py",
                "src/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
                "src/docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
                "src/r1/scripts/configs/trackp_ada_v1.json", "pins-full.json"):
        p = IWD / rel
        hashes["support"][rel] = {"exists": p.exists(), "sha256": sha256_file(p) if p.exists() else None}
        if not p.exists():
            hashes["ok"] = False
            hashes["mismatches"].append(f"missing {rel}")
    result["hashes"] = hashes
    if not hashes["ok"]:
        result["errors"] = errors + hashes["mismatches"]
        Path("result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
        return 2

    # ---- monitor ----
    samples = []
    stop_mon = threading.Event()
    pids = {"proposer": None, "sidecar": None}

    def monitor():
        while not stop_mon.is_set():
            g = gpu_snapshot(selected_uuid)
            pm = proc_metrics(pids["proposer"])
            sm = proc_metrics(pids["sidecar"])
            samples.append({"t": round(time.time() - T0, 3), "utc": utc(), "gpu": g,
                            "proposer": pm, "sidecar": sm})
            stop_mon.wait(1.0)

    mon = threading.Thread(target=monitor, daemon=True)
    mon.start()
    time.sleep(1.2)

    baseline = samples[-1]["gpu"]["selected"] if samples and samples[-1]["gpu"]["selected"] else None
    result["gpu_baseline"] = baseline
    if baseline is None:
        errors.append("assigned GPU not identified in nvidia-smi snapshot")
        result["gpu_snapshot_before"] = samples[-1]["gpu"] if samples else None

    # ---- start proposer ----
    proposer_log = IWD / "proposer.log"
    proposer_argv = [str(server), "-m", str(gemma), "--alias", "gemma4_31b", "-c", "32768",
                     "-ngl", "999", "-np", "1", "--jinja", "--chat-template-kwargs",
                     '{"enable_thinking":false}', "--cache-type-k", "q8_0", "--cache-type-v", "q8_0",
                     "--no-webui", "--host", "127.0.0.1", "--port", str(PROPOSER_PORT),
                     "--threads", "2"]
    result["proposer_argv"] = proposer_argv
    log("starting proposer")
    p_env = os.environ.copy()
    p_env.update({"OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2"})
    t_prop = time.perf_counter()
    with open(proposer_log, "wb") as plog:
        prop = subprocess.Popen(proposer_argv, stdout=plog, stderr=subprocess.STDOUT,
                                cwd=str(IWD), env=p_env, start_new_session=True)
    pids["proposer"] = prop.pid
    result["proposer_pid"] = prop.pid
    prop_health = wait_health(f"http://127.0.0.1:{PROPOSER_PORT}/health", prop.pid, timeout=600)
    result["proposer_startup"] = {"seconds": time.perf_counter() - t_prop, **prop_health}
    if not prop_health["ok"]:
        errors.append(f"proposer health failed: {prop_health.get('error')}")

    # ---- start sidecar ----
    sidecar_log = IWD / "sidecar.log"
    sidecar_code = IWD / "sidecar_service.py"
    sidecar_code.write_text('''import json, os, sys, time\n'''
        '''from pathlib import Path\nfrom urllib.parse import urlparse\n'''
        '''root = Path(sys.argv[1]).resolve()\n'''
        '''src = root / "src"\nharness = root / "harness"\npydeps = root / "pydeps"\n'''
        '''for p in (str(pydeps), str(src), str(harness / "src")):\n'''
        '''    if p not in sys.path:\n        sys.path.insert(0, p)\n'''
        '''os.environ["AR_HARNESS_ROOT"] = str(harness)\n'''
        '''os.environ["PYTHONDONTWRITEBYTECODE"] = "1"\n'''
        '''pins = json.loads((root / "pins-full.json").read_text())\n'''
        '''url = pins["a4_pins"]["sidecar"]["url"]\nport = urlparse(url).port\n'''
        '''if not port:\n    raise SystemExit("STOP: sidecar url lacks a port")\n'''
        '''from r1.c3 import d3c_sidecar as C\n'''
        '''dep = C.bind_d3c_a5(\n'''
        '''    record_path=src / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",\n'''
        '''    record_sha256="4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178",\n'''
        '''    artifacts=root / "artefacts",\n'''
        '''    base=root / "qwen3.5-4b-base",\n'''
        '''    host_config=src / "r1/scripts/configs/trackp_ada_v1.json",\n'''
        '''    manifest_path=src / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",\n'''
        ''')\n'''
        '''sidecar = C.serve(dep)\n'''
        '''started = sidecar.start("127.0.0.1", port)\n'''
        '''print(json.dumps({"url": started, "pid": os.getpid(), "digest": sidecar.digest,\n'''
        '''                  "version": sidecar.version}, sort_keys=True), flush=True)\n'''
        '''while True:\n    time.sleep(3600)\n''')
    sidecar_argv = ["/opt/r1/envs/trackp/bin/python3", "-B", str(sidecar_code), str(IWD)]
    result["sidecar_argv"] = sidecar_argv
    result["sidecar_ports"] = {"url_from_pins": None}
    try:
        pins_doc = json.loads((IWD / "pins-full.json").read_text())
        result["sidecar_ports"]["url_from_pins"] = pins_doc["a4_pins"]["sidecar"]["url"]
        result["sidecar_ports"]["expected_digest_from_pins"] = pins_doc["a4_pins"]["sidecar"]["expected_digest"]
    except Exception as exc:
        errors.append(f"pins read error: {exc!r}")
    log("starting sidecar")
    s_env = os.environ.copy()
    s_env.update({"OMP_NUM_THREADS": "2", "MKL_NUM_THREADS": "2", "OPENBLAS_NUM_THREADS": "2",
                  "HF_HUB_OFFLINE": "1", "TRANSFORMERS_OFFLINE": "1", "TOKENIZERS_PARALLELISM": "false",
                  "PYTHONUNBUFFERED": "1", "PYTHONDONTWRITEBYTECODE": "1"})
    t_side = time.perf_counter()
    with open(sidecar_log, "wb") as slog:
        side = subprocess.Popen(sidecar_argv, stdout=slog, stderr=subprocess.STDOUT,
                                cwd=str(IWD), env=s_env, start_new_session=True)
    pids["sidecar"] = side.pid
    result["sidecar_pid"] = side.pid
    side_health = wait_health(f"http://127.0.0.1:{SIDECAR_PORT}/health", side.pid, timeout=900,
                              digest_expected=SIDECAR_DIGEST)
    result["sidecar_startup"] = {"seconds": time.perf_counter() - t_side, **side_health}
    if not side_health["ok"]:
        errors.append(f"sidecar health failed: {side_health.get('error')}")
    time.sleep(2.0)

    # ---- synthetic requests ----
    result["proposer_requests"] = []
    result["sidecar_requests"] = []
    result["concurrent_pair"] = None
    if prop_health["ok"]:
        for i in range(3):
            r = http_json(f"http://127.0.0.1:{PROPOSER_PORT}/v1/chat/completions", {
                "model": "gemma4_31b",
                "messages": [{"role": "user", "content": f"Synthetic engineering probe request {i}: reply with OK."}],
                "max_tokens": 8, "temperature": 0.0,
            }, timeout=300)
            result["proposer_requests"].append(r)
            log(f"proposer request {i}: ok={r.get('ok')} status={r.get('status')} s={round(r['seconds'],3)}")
    if side_health["ok"]:
        row = {"node": "mlgym_fmnist", "features": {"synthetic": True},
               "prompt": {"state": "Synthetic engineering probe state text for service timing only.",
                          "proposal": "Synthetic engineering probe proposal text for service timing only."}}
        for i in range(3):
            r = http_json(f"http://127.0.0.1:{SIDECAR_PORT}/forecast", {"row": row}, timeout=300)
            ok = r.get("ok") and isinstance(r.get("json", {}).get("probs"), list) and len(r["json"]["probs"]) == 12
            r["valid_12_probs"] = bool(ok)
            result["sidecar_requests"].append(r)
            log(f"sidecar request {i}: ok={r.get('ok')} status={r.get('status')} s={round(r['seconds'],3)} valid={ok}")
    if prop_health["ok"] and side_health["ok"]:
        pair = {}
        def do_prop():
            pair["proposer"] = http_json(f"http://127.0.0.1:{PROPOSER_PORT}/v1/chat/completions", {
                "model": "gemma4_31b",
                "messages": [{"role": "user", "content": "Synthetic concurrent probe: reply OK."}],
                "max_tokens": 8, "temperature": 0.0}, timeout=300)
        def do_side():
            row = {"node": "mlgym_fmnist", "features": {"synthetic": True},
                   "prompt": {"state": "Synthetic concurrent state text for service timing only.",
                              "proposal": "Synthetic concurrent proposal text for service timing only."}}
            pair["sidecar"] = http_json(f"http://127.0.0.1:{SIDECAR_PORT}/forecast", {"row": row}, timeout=300)
        tp = threading.Thread(target=do_prop)
        ts = threading.Thread(target=do_side)
        tp.start(); ts.start(); tp.join(); ts.join()
        result["concurrent_pair"] = pair
        log("concurrent pair done")

    # ---- stop services cleanly ----
    stop_mon.set()
    mon.join(timeout=5)
    def stop_proc(name, popen):
        info = {"pid": popen.pid, "alive_before": alive(popen.pid)}
        try:
            os.killpg(popen.pid, signal.SIGTERM)
        except Exception as exc:
            info["term_error"] = repr(exc)
        try:
            info["rc"] = popen.wait(timeout=15)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(popen.pid, signal.SIGKILL)
            except Exception:
                pass
            try:
                info["rc"] = popen.wait(timeout=5)
            except Exception as exc:
                info["rc"] = None
                info["kill_error"] = repr(exc)
            info["forced_kill"] = True
        info["alive_after"] = alive(popen.pid)
        return info
    result["termination"] = {
        "proposer": stop_proc("proposer", prop),
        "sidecar": stop_proc("sidecar", side),
    }
    time.sleep(2.0)
    result["gpu_after_stop"] = gpu_snapshot(selected_uuid)
    result["termination"]["own_apps_after_stop"] = [
        a for a in result["gpu_after_stop"]["apps"]
        if a.get("pid") in {str(p) for p in [prop.pid, side.pid]}
    ]
    result["termination"]["clean"] = not any(
        (result["termination"][k].get("alive_after") or False) for k in ("proposer", "sidecar"))

    # ---- summarize monitor ----
    def summarize():
        out = {}
        gpu_used = []
        for s in samples:
            sel = s["gpu"].get("selected")
            if sel:
                gpu_used.append(sel["used_mib"])
        base_mib = baseline["used_mib"] if baseline else None
        out["gpu_used_mib_min"] = min(gpu_used) if gpu_used else None
        out["gpu_used_mib_max"] = max(gpu_used) if gpu_used else None
        out["gpu_peak_delta_mib_from_baseline"] = (
            max(gpu_used) - base_mib if gpu_used and base_mib is not None else None)
        for svc in ("proposer", "sidecar"):
            key_rss = f"{svc}_peak_rss_kb"
            key_cpu = f"{svc}_max_cpu_percent"
            out[key_rss] = max((s[svc]["rss_kb"] for s in samples), default=0)
            cpu_max = 0.0
            prev = None
            for s in samples:
                cur = (s["t"], s[svc]["ticks"])
                if prev is not None and cur[0] > prev[0]:
                    pct = (cur[1] - prev[1]) / CLK_TCK / (cur[0] - prev[0]) * 100.0
                    cpu_max = max(cpu_max, pct)
                prev = cur
            out[key_cpu] = round(cpu_max, 3)
        out["combined_peak_rss_kb"] = max(
            (s["proposer"]["rss_kb"] + s["sidecar"]["rss_kb"] for s in samples), default=0)
        out["samples"] = len(samples)
        out["nvidia_smi_sample_errors"] = sum(
            1 for s in samples if not s["gpu"].get("gpus"))
        return out
    result["monitor_summary"] = summarize()
    # write monitor CSV (compact)
    lines = ["t,utc,gpu_used_mib,gpu_free_mib,proposer_rss_kb,proposer_ticks,sidecar_rss_kb,sidecar_ticks,"
             "proposer_pids,sidecar_pids,apps"]
    for s in samples:
        sel = s["gpu"].get("selected") or {}
        apps = ";".join(f"{a.get('pid')}:{a.get('used_mib')}" for a in s["gpu"].get("apps", []))
        lines.append(",".join(str(x) for x in [
            s["t"], s["utc"], sel.get("used_mib"), sel.get("free_mib"),
            s["proposer"]["rss_kb"], s["proposer"]["ticks"],
            s["sidecar"]["rss_kb"], s["sidecar"]["ticks"],
            " ".join(map(str, s["proposer"]["pids"])), " ".join(map(str, s["sidecar"]["pids"])),
            apps]))
    Path("monitor.csv").write_text("\n".join(lines) + "\n")
    result["samples"] = samples
    result["errors"] = errors
    result["finished_utc"] = utc()
    result["wall_seconds"] = time.time() - T0
    # compact result without huge sample raw gpus? keep samples but cap maybe; write full result; monitor.csv too.
    Path("result.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    Path("identity.txt").write_text(json.dumps(result["identity_commands"], indent=2, sort_keys=True) + "\n")
    Path("hashes.json").write_text(json.dumps(result["hashes"], indent=2, sort_keys=True) + "\n")
    log(f"probe finished errors={len(errors)} wall={round(result['wall_seconds'],1)}s")
    return 0 if (not errors and result["termination"]["clean"]) else 3


if __name__ == "__main__":
    sys.exit(main())
