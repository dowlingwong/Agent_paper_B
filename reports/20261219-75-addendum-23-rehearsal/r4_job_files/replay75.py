#!/usr/bin/env python3
"""compute/20261219-75 addendum 23 r4: A100 §4F service qualification and c replay (engineering only)."""
from __future__ import annotations
import concurrent.futures, ctypes, hashlib, json, math, os, re, signal, socket, subprocess, sys, threading, time, traceback, uuid
from pathlib import Path
import urllib.error, urllib.request

IWD = Path(__file__).resolve().parent
JOB_KEY = "pbc-20261219-75-a100-qual-r4"
TASK = "compute/20261219-75 addendum 23"
FIXTURE_SHA = "0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4"
FALLBACK_STOP_SHARE = 0.01
IMAGE_DIGEST = "ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949"
SUPPORT_SHA = "39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159"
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
SIDECAR_PORT = 18098
PROPOSER_PORT = 18097
CLK_TCK = os.sysconf("SC_CLK_TCK")
OUT = IWD / "receipt"
BIN = Path("/opt/r1/llama/bin/llama-server")
PIN = "620d2225cc436ab0b001e3200e590e3b286ef9ab"
SERVER = "http://127.0.0.1:"
PROC = {}; SAMPLES = []; STOP = threading.Event(); MODE = {"name": None}
DATA = {"key": JOB_KEY, "task": TASK, "schema": "pbc_4f_a100_qualification_result/v3",
        "status": "FAIL", "started": utc() if False else None,
        "modes": {}, "errors": [], "services": {}, "fixture_sha256": FIXTURE_SHA,
        "workload": {"manager_calls_per_campaign": 20, "worker_runs_per_campaign": 20,
                     "worker_seconds_per_campaign": 32.27698792645242,
                     "sidecar_forecasts_per_sidecar_arm_campaign": 6, "arm_weights": {"K":0.25,"P":0.25,"L":0.25,"X":0.25},
                     "tolerances": {"forecast_max_abs": 1e-5, "forecast_l1": 1e-4},
                     "fallback_stop_share": FALLBACK_STOP_SHARE,
                     "fallback_rule": "non-200 sidecar reply follows production: A1 fallback answers, logged prior_unavailable and counted; qualification FAILs if fallback share >1% or any non-ContextOverflow error; proposer non-200 FAILs; never retry"},
        "requests": [], "http_exchanges": [], "request_failures": [],
        "sidecar_fallbacks": [], "fallback_summary": {},
        "decision_checks": {}, "prop_matching": {}, "sidecar_matching": {}}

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

def _body_text(raw):
    return raw[:4096].decode("utf-8", errors="replace")

def http_json(url, payload=None, timeout=300):
    t0 = time.perf_counter(); data = None; headers = {"Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode(); headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if payload is not None else "GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read(); elapsed = time.perf_counter() - t0
            body = {"ok": True, "status": resp.status, "seconds": elapsed,
                    "raw_bytes": len(raw), "body": _body_text(raw),
                    "body_truncated": len(raw) > 4096, "exception_chain": []}
            try:
                body["json"] = json.loads(raw.decode())
            except Exception as exc:
                body.update(ok=False, error=f"invalid JSON response: {exc!r}",
                            exception_chain=traceback.format_exc(limit=12))
            return body
    except urllib.error.HTTPError as exc:
        try:
            raw = exc.read()
        except Exception as read_exc:
            raw = b""; body_read_error = repr(read_exc)
        else:
            body_read_error = None
        return {"ok": False, "status": exc.code, "seconds": time.perf_counter() - t0,
                "raw_bytes": len(raw), "body": _body_text(raw),
                "body_truncated": len(raw) > 4096,
                "error": f"HTTPError {exc.code}" + (f"; body_read_error {body_read_error}" if body_read_error else ""),
                "exception_chain": traceback.format_exc(limit=12)}
    except Exception as exc:
        return {"ok": False, "status": None, "seconds": time.perf_counter() - t0,
                "raw_bytes": 0, "body": "", "body_truncated": False,
                "error": repr(exc), "exception_chain": traceback.format_exc(limit=12)}

def exchange_record(service, step, step_index, r):
    return {"service": service, "mode": MODE.get("name"),
            "step_index": step_index,
            "trial_id": step.get("trial_id") if isinstance(step, dict) else None,
            "status": r.get("status"), "ok": bool(r.get("ok")),
            "seconds": r.get("seconds"), "raw_bytes": r.get("raw_bytes"),
            "body": r.get("body", "")[:4096],
            "body_truncated": bool(r.get("body_truncated")),
            "error": r.get("error"),
            "exception_chain": r.get("exception_chain") or []}

def record_exchange(rec):
    DATA.setdefault("http_exchanges", []).append(rec)

def fail_request(r, rec, label, exc):
    detail = {"label": label, "status": r.get("status"), "body": r.get("body", "")[:4096],
              "body_truncated": bool(r.get("body_truncated")), "error": r.get("error"),
              "response_exception_chain": r.get("exception_chain") or [],
              "validation_error": repr(exc),
              "validation_exception_chain": traceback.format_exc(limit=12)}
    DATA.setdefault("request_failures", []).append({**rec, **detail})
    save()
    raise ValueError(f"{label} failed: {exc}; status={detail['status']}; body={detail['body']!r}; "
                     f"exception_chain={detail['validation_exception_chain']}; "
                     f"response_chain={detail['response_exception_chain']}") from exc

def wait_health(url, pid, timeout=300, digest_expected=None):
    t0 = time.perf_counter(); last = ""
    while time.perf_counter() - t0 < timeout:
        if pid is not None and pid.poll() is not None:
            return {"ok": False, "seconds": time.perf_counter() - t0, "error": "process exited before health", "last": last}
        r = http_json(url, timeout=3)
        if r["ok"] and r.get("json", {}).get("status") == "ok":
            j = r["json"]
            if digest_expected is not None and j.get("digest") != digest_expected:
                return {"ok": False, "seconds": time.perf_counter() - t0, "error": f"health digest mismatch {j.get('digest')}", "json": j}
            return {"ok": True, "seconds": time.perf_counter() - t0, "json": j, "first_http_s": r["seconds"]}
        last = r.get("error") or r.get("body") or str(r.get("status")); time.sleep(0.5)
    return {"ok": False, "seconds": time.perf_counter() - t0, "error": "health timeout", "last": last}

def read_stat(pid):
    try:
        raw = Path(f"/proc/{pid}/stat").read_text(); rp = raw.rfind(")"); rest = raw[rp + 2:].split()
        return {"ppid": int(rest[1]), "ticks": int(rest[11]) + int(rest[12])}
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
    out = {root_pid}; changed = True
    while changed:
        changed = False
        for pid, s in stats.items():
            if pid not in out and s["ppid"] in out:
                out.add(pid); changed = True
    return sorted(out)

def proc_metrics(root_pid):
    pids = tree_pids(root_pid); ticks = 0; rss = 0
    for pid in pids:
        s = read_stat(pid)
        if s:
            ticks += s["ticks"]
        rss += read_rss_kb(pid)
    return {"pids": pids, "ticks": ticks, "rss_kb": rss}

def snapshot(cv):
    raw = run(["nvidia-smi", "-i", cv, "--query-gpu=uuid,name,memory.total,memory.used,memory.free", "--format=csv,noheader,nounits"], timeout=5)
    if raw.get("rc") != 0:
        raise ValueError("nvidia-smi unavailable")
    uid, name, total, used, free = [x.strip() for x in raw["stdout"].split(",")]
    if uid != cv or name != "NVIDIA A100-PCIE-40GB":
        raise ValueError("wrong accelerator")
    return dict(uuid=uid, name=name, total=int(total), used=int(used), free=int(free))

def monitor(cv):
    try:
        prior = {}
        with (OUT / "monitor.jsonl").open("x") as out:
            while not STOP.is_set():
                gpu = snapshot(cv); now = time.monotonic()
                row = dict(t=now, mode=MODE["name"], used_mib=gpu["used"], free_mib=gpu["free"])
                for k, proc in list(PROC.items()):
                    m = proc_metrics(proc.pid); t, ticks = prior.get(k, (now, m["ticks"]))
                    m["cpu_pct"] = max(0, m["ticks"] - ticks) * 100 / (CLK_TCK * max(now - t, 1e-6))
                    prior[k] = (now, m["ticks"]); row[k] = m
                SAMPLES.append(row); out.write(json.dumps(row) + "\n"); out.flush(); STOP.wait(0.5)
    except Exception as e:
        DATA["errors"].append("monitor " + repr(e)); STOP.set()

def assigned(cv, assignments):
    if not re.fullmatch(r"GPU-[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", cv):
        raise ValueError("expected a single CUDA_VISIBLE_DEVICES full UUID")
    if not assignments:
        raise ValueError("missing independent AssignedGPUs")
    for raw in assignments:
        value = raw.strip().strip('"').lower().replace("gpu_", "gpu-")
        if value != cv.lower() and value != cv[:12].lower():
            raise ValueError("AssignedGPUs differs or multiple devices allocated")
    return cv

def get_assignment():
    ad = {}; sources = {}
    for k in ("_CONDOR_JOB_AD", "_CONDOR_MACHINE_AD"):
        p = os.environ.get(k)
        if p and Path(p).is_file():
            attrs = {l.split("=", 1)[0].strip().lower(): l.split("=", 1)[1].strip().strip('"')
                     for l in Path(p).read_text().splitlines() if "=" in l}
            if k == "_CONDOR_JOB_AD":
                ad = {x: attrs.get(x) for x in ("jobstartdate", "qdate", "globaljobid", "requestgpus", "numjobstarts", "containerimage", "RemoteWallClockTime")}
            if "assignedgpus" in attrs and attrs["assignedgpus"].lower() != "undefined":
                sources[k] = attrs["assignedgpus"]
    for k in ("PBC_ASSIGNED", "_CONDOR_AssignedGPUs", "AssignedGPUs"):
        if os.environ.get(k) and os.environ[k] not in ("UNASSIGNED", "undefined"):
            sources[k] = os.environ[k]
    cv = os.environ.get("CUDA_VISIBLE_DEVICES", "")
    DATA.update(job_ad=ad, assignment=sources, cuda_visible_devices=cv)
    save(); assigned(cv, list(sources.values()))
    if ad.get("requestgpus") != "1" or IMAGE_DIGEST not in str(ad.get("containerimage")):
        raise ValueError("unexpected job ad")
    if int(ad.get("numjobstarts") or "0") > 1:
        raise ValueError("replay")
    remaining = int(ad["jobstartdate"]) + 2400 - int(time.time())
    if remaining < 180:
        raise ValueError("insufficient time after transfer")
    signal.alarm(min(remaining, 2100)); return cv

def verify_cuda(cv):
    lib = ctypes.CDLL("libcuda.so.1")
    count, dev, uid = ctypes.c_int(), ctypes.c_int(), (ctypes.c_ubyte * 16)()
    if lib.cuInit(0) != 0 or lib.cuDeviceGetCount(ctypes.byref(count)) != 0 or count.value != 1:
        raise ValueError("CUDA count")
    if lib.cuDeviceGet(ctypes.byref(dev), 0) != 0 or lib.cuDeviceGetUuid(ctypes.byref(uid), dev) != 0:
        raise ValueError("CUDA identity")
    if "GPU-" + str(uuid.UUID(bytes=bytes(uid))) != cv:
        raise ValueError("CUDA identity differs from lease")

def save():
    p = OUT / "result.tmp"
    p.write_text(json.dumps(DATA, indent=2, sort_keys=True, allow_nan=False) + "\n")
    p.replace(OUT / "result.json")

def check(ok, why):
    if not ok:
        raise ValueError(why)

def launch(name, cmd, port, cv, digest=None, mode=None):
    check(not STOP.is_set() and os.environ["CUDA_VISIBLE_DEVICES"] == cv, "assignment changed")
    with socket.socket() as sock:
        # addendum 23: SO_REUSEADDR so a stopped server's TIME_WAIT does not block
        # a restart on the same fixed port; a listening socket is still refused.
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("127.0.0.1", port))
    start = time.monotonic()
    with (OUT / (name + ".log")).open("xb") as f:
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
    PROC[name] = proc
    record = {"pid": proc.pid, "argv": cmd, "cuda": cv, "mode": mode}
    DATA["services"].setdefault(mode, {})[name] = record
    health = wait_health(SERVER + str(port) + "/health", proc, digest_expected=digest)
    record.update(health=health, startup_s=time.monotonic() - start)
    save()
    check(proc.poll() is None and health["ok"], name + " health failed")
    return proc

def stop_services():
    out = {}
    for name, p in reversed(list(PROC.items())):
        try:
            if p.poll() is not None:
                out[name] = {"exit": p.poll(), "early": True}
            else:
                os.killpg(p.pid, signal.SIGTERM)
                try:
                    p.wait(timeout=15)
                except subprocess.TimeoutExpired:
                    os.killpg(p.pid, signal.SIGKILL); p.wait(timeout=5)
                    out[name] = {"exit": p.poll(), "forced_kill": True}
                else:
                    out[name] = {"exit": p.poll(), "forced_kill": False}
            if Path("/proc/" + str(p.pid)).exists():
                raise ValueError(name + " still present")
        except Exception as exc:
            DATA["errors"].append("cleanup " + repr(exc)); out[name] = {"error": repr(exc)}
        finally:
            PROC.pop(name, None)
    return out

def valid_proposer(r):
    if not r.get("ok") or r.get("status") != 200:
        raise ValueError("proposer HTTP request failed")
    j = r["json"]; ch = j.get("choices")
    if not isinstance(ch, list) or len(ch) != 1 or not ch[0].get("message", {}).get("content", "").strip():
        raise ValueError("empty generation")
    u = j.get("usage") or {}
    if not isinstance(u.get("completion_tokens"), int) or u["completion_tokens"] <= 0:
        raise ValueError("empty token count")
    return {"content": ch[0]["message"]["content"], "content_sha256": hashlib.sha256(ch[0]["message"]["content"].encode()).hexdigest(),
            "prompt_tokens": u.get("prompt_tokens"), "completion_tokens": u.get("completion_tokens"),
            "seconds": r["seconds"], "raw_bytes": r.get("raw_bytes")}

def valid_sidecar(r):
    if not r.get("ok") or r.get("status") != 200:
        raise ValueError("sidecar HTTP request failed")
    j = r["json"]; probs = j.get("probs")
    if j.get("digest") != SIDECAR_DIGEST:
        raise ValueError("wrong sidecar digest")
    if not isinstance(probs, list) or len(probs) != 12 or not all(type(x) in (int, float) and math.isfinite(x) and 0 <= x <= 1 for x in probs) or abs(sum(probs) - 1.0) > 1e-5:
        raise ValueError("invalid probabilities")
    return {"probs": [float(x) for x in probs], "digest": j.get("digest"), "version": j.get("version"),
            "compute_s": j.get("compute_s"), "seconds": r["seconds"]}

def call_manager(step, seed=None, step_index=None):
    payload = {"model": "gemma4_31b", "messages": [{"role": "user", "content": step["prompt"]}],
               "max_tokens": 4096, "temperature": 0.2, "seed": int(seed if seed is not None else step["seed"]),
               "cache_prompt": False}
    r = http_json(SERVER + str(PROPOSER_PORT) + "/v1/chat/completions", payload, 600)
    rec = exchange_record("proposer", step, step_index, r); record_exchange(rec)
    try:
        return valid_proposer(r)
    except Exception as exc:
        fail_request(r, rec, f"proposer request at step {step_index}", exc)

def sidecar_fallback(step, step_index, r):
    """Production D3SidecarPrior.forecast behaviour on a non-200 reply: the fallback
    (A1) prior answers, prior_unavailable is logged and counted, and the request is
    never retried.  Qualification evaluates the fallback share at the end."""
    body = r.get("body", "") or ""
    cls = "ContextOverflow" if "ContextOverflow" in body else "NonContextOverflowError"
    fb = {"service": "sidecar", "mode": MODE.get("name"), "step_index": step_index,
          "trial_id": step.get("trial_id") if isinstance(step, dict) else None,
          "event": "prior_unavailable", "error_class": cls,
          "status": r.get("status"), "body": body[:4096],
          "body_truncated": bool(r.get("body_truncated")),
          "error": r.get("error"), "exception_chain": r.get("exception_chain") or [],
          "seconds": r.get("seconds"), "retry": False}
    DATA.setdefault("sidecar_fallbacks", []).append(fb)
    save()
    probs = [float(x) for x in step["a1_vector"]]
    return {"probs": probs, "digest": SIDECAR_DIGEST, "version": "fallback/A1",
            "compute_s": None, "seconds": r.get("seconds"), "fallback": True,
            "fallback_class": cls,
            "http": {"status": r.get("status"), "body": body[:4096],
                     "body_truncated": bool(r.get("body_truncated")),
                     "error": r.get("error"), "exception_chain": r.get("exception_chain") or []},
            "a1_vector_sha256": hashlib.sha256(
                json.dumps(probs, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}


def call_sidecar(step, step_index=None):
    payload = {"row": {"node": step["node"], "features": {"synthetic": "cleared_timing_fixture"},
                       "prompt": {"state": step["sidecar_state"],
                                  "proposal": step["sidecar_proposal"]}}}
    r = http_json(SERVER + str(SIDECAR_PORT) + "/forecast", payload, 600)
    rec = exchange_record("sidecar", step, step_index, r); record_exchange(rec)
    if r.get("status") != 200:
        # Follow production on any non-200 HTTP reply: record/log/count fallback, no retry.
        return sidecar_fallback(step, step_index, r)
    try:
        return valid_sidecar(r)
    except Exception as exc:
        fail_request(r, rec, f"sidecar request at step {step_index}", exc)

def read_placement(path):
    try:
        return json.loads(Path(path).read_text())
    except Exception as exc:
        return {"error": repr(exc), "path": str(path)}

_MIDPOINTS = [-4.0, -2.5, -1.5, -0.75, -0.325, 0.0, 0.325, 0.75, 1.5, 2.5, 4.0]
_SQRT2 = math.sqrt(2.0)
_INV_SQRT2PI = 1.0 / math.sqrt(2.0 * math.pi)

def _phi(z):
    return math.exp(-0.5 * z * z) * _INV_SQRT2PI

def _sf(z):
    return 0.5 * math.erfc(z / _SQRT2)

def _moments(probs, sigma_node, tau_floor_z=0.15):
    p = [float(x) for x in probs]
    if len(p) != 12:
        raise ValueError("12 bins required")
    pi = p[0]
    q = p[1:]
    mass = sum(q)
    if mass > 0:
        q = [x / mass for x in q]
    else:
        q = [1.0 / 11.0] * 11
    mu_z = sum(x * m for x, m in zip(q, _MIDPOINTS))
    var_z = sum(x * (m - mu_z) ** 2 for x, m in zip(q, _MIDPOINTS))
    tau_z = max(math.sqrt(max(var_z, 0.0)), tau_floor_z)
    return pi, mu_z * sigma_node, tau_z * sigma_node

def _tstar(mu, tau, sigma):
    if tau <= 0:
        raise ValueError("tau must be positive")
    return -mu * sigma * sigma / (tau * tau)

def _execute(pi, mu, tau, sigma, g):
    s = math.sqrt(tau * tau + sigma * sigma)
    ts = _tstar(mu, tau, sigma)
    z = (ts - mu) / s
    val = mu * _sf(z) + (tau * tau / s) * _phi(z)
    return (1.0 - pi) * val >= g

def _keep(delta_hat, mu, tau, sigma):
    return float(delta_hat) > _tstar(mu, tau, sigma)

def ledger_replay(fixture, prop_responses, side_responses, mode, order):
    out = {"mode": mode, "order": list(order), "arms": {}, "steps": []}
    for arm in order:
        prev = "0" * 64; entries = []
        for i, step in enumerate(fixture["steps"]):
            sig = float(step["sigma_node"]); delta = float(step["delta_hat"]); g = 0.1 * sig
            rec = {"seq": i + 1, "arm": arm, "trial_id": step["trial_id"], "node": step["node"],
                   "sigma_node": sig, "delta_hat": delta, "g": g,
                   "manager_prompt_sha256": hashlib.sha256(step["prompt"].encode()).hexdigest(),
                   "sidecar_state_sha256": hashlib.sha256(step["sidecar_state"].encode()).hexdigest(),
                   "manager_content_sha256": prop_responses[i]["content_sha256"],
                   "manager_prompt_tokens": prop_responses[i]["prompt_tokens"],
                   "manager_completion_tokens": prop_responses[i]["completion_tokens"]}
            if arm in ("K", "P"):
                probs = side_responses[i]["probs"]; pi, mu, tau = _moments(probs, sig, tau_floor_z=0.15)
                ex = bool(_execute(pi, mu, tau, sig, g))
                tstar = float(_tstar(mu, tau, sig))
                keep = bool(ex and _keep(delta, mu, tau, sig))
                action = "skip" if not ex else ("keep" if keep else "discard")
                rec.update({"forecast_source": "sidecar", "probs": probs, "sidecar_digest": side_responses[i]["digest"],
                            "sidecar_version": side_responses[i]["version"],
                            "sidecar_fallback": bool(side_responses[i].get("fallback")),
                            "sidecar_fallback_class": side_responses[i].get("fallback_class"),
                            "pi": float(pi), "mu": float(mu),
                            "tau": float(tau), "t_star": tstar, "execute": ex, "keep": keep, "action": action})
            elif arm == "L":
                eta = float(step["ladder_eta"]); keep = bool(delta > eta)
                rec.update({"forecast_source": "ladder_no_forecast", "ladder_c": float(step["ladder_c"]),
                            "ladder_eta": eta, "execute": True, "keep": keep, "action": "keep" if keep else "discard"})
            else:
                probs = [float(x) for x in step["a1_vector"]]; pi, mu, tau = _moments(probs, sig, tau_floor_z=0.15)
                ex = bool(_execute(pi, mu, tau, sig, g)); tstar = float(_tstar(mu, tau, sig))
                keep = bool(ex and _keep(delta, mu, tau, sig))
                action = "skip" if not ex else ("keep" if keep else "discard")
                rec.update({"forecast_source": "cleared_a1_history_fixture", "probs": probs, "pi": float(pi),
                            "mu": float(mu), "tau": float(tau), "t_star": tstar, "execute": ex, "keep": keep, "action": action})
            rec["prev_hash"] = prev
            canon = json.dumps(rec, sort_keys=True, separators=(",", ":"), allow_nan=False)
            h = hashlib.sha256((prev + "\n" + canon).encode()).hexdigest()
            rec["hash"] = h; prev = h; entries.append(rec); out["steps"].append(rec)
        out["arms"][arm] = {"decisions": [[e["action"], e["execute"], e["keep"]] for e in entries],
                            "ledger_sha256": hashlib.sha256(json.dumps(entries, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()}
    combined = json.dumps(out["arms"], sort_keys=True, separators=(",", ":")).encode()
    out["combined_sha256"] = hashlib.sha256(combined).hexdigest()
    return out

def main():
    global DATA
    DATA["started"] = utc(); DATA["script_start_epoch"] = time.time()
    signal.signal(signal.SIGTERM, lambda *a: (_ for _ in ()).throw(TimeoutError("shutdown")))
    signal.signal(signal.SIGINT, lambda *a: (_ for _ in ()).throw(TimeoutError("shutdown")))
    signal.signal(signal.SIGALRM, lambda *a: (_ for _ in ()).throw(TimeoutError("deadline")))
    mon = None; ok = False; cv = None
    try:
        # fixture / support checks
        fx_path = IWD / "replay_fixture.json"
        check(sha256_file(fx_path) == FIXTURE_SHA, "fixture sha256 differs")
        fixture = json.loads(fx_path.read_text())
        check(fixture.get("schema") == "pbc_4f_a100_qualification_fixture/v2", "fixture schema differs")
        check(len(fixture["steps"]) == 8, "fixture needs 8 steps")
        for s in fixture["steps"]:
            check(s.get("sidecar_state") and s.get("sidecar_proposal") and s.get("sidecar_state_tokens") <= 1024,
                  "fixture missing production sidecar state/proposal or state >1024")
        check(sha256_file(IWD / "support.tar") == SUPPORT_SHA, "support.tar sha256 differs")
        DATA["fixture"] = {"sha256": FIXTURE_SHA, "steps": [{"trial_id": s["trial_id"], "node": s["node"],
                          "prompt_chars": s["prompt_chars"], "seed": s["seed"],
                          "sidecar_state_sha256": s["sidecar_state_sha256"],
                          "sidecar_state_tokens": s["sidecar_state_tokens"],
                          "sidecar_proposal_sha256": s["sidecar_proposal_sha256"]} for s in fixture["steps"]]}
        cv = get_assignment()
        mon = threading.Thread(target=monitor, args=(cv,), daemon=True); mon.start()
        verify_cuda(cv)
        DATA["initial"] = snapshot(cv); check(DATA["initial"]["free"] >= 34000, "insufficient free memory")
        # model file prep/hashes as probe c
        root = IWD / QWEN_DIR_NAME
        for name in QWEN_FILES:
            if name.endswith(".safetensors"):
                check(not (root / name).exists(), "duplicate shard")
                (IWD / name).rename(root / name)
        check(set(p.name for p in root.iterdir()) == set(QWEN_FILES), "wrong Qwen file set")
        files = {**{root / k: v for k, v in QWEN_FILES.items()}, IWD / GEMMA_NAME: GEMMA_SHA}
        DATA["hashes"] = {}
        for path, expected in files.items():
            check(path.is_file() and not path.is_symlink(), "missing model input")
            digest = sha256_file(path); DATA["hashes"][path.name] = digest
            check(digest == expected, "input digest " + path.name)
        commit = Path("/opt/r1/LLAMA_CPP_COMMIT").read_text().strip(); check(commit == PIN, "llama.cpp revision")
        DATA.update(image=IMAGE_DIGEST, commit=commit,
                    binaries={p.name: sha256_file(p) for p in BIN.parent.iterdir() if p.is_file() and (p == BIN or "libggml-cuda" in p.name)},
                    version=run([str(BIN), "--version"]))
        check(DATA["version"]["rc"] == 0 and PIN[:9] in str(DATA["version"]), "server version")
        prop_base = [str(BIN), "-m", str(IWD / GEMMA_NAME), "--alias", "gemma4_31b", "-c", "32768", "-ngl", "999", "-np", "1",
                     "--jinja", "--chat-template-kwargs", '{"enable_thinking":false}', "--cache-type-k", "q8_0",
                     "--cache-type-v", "q8_0", "--no-webui", "--host", "127.0.0.1", "--port", str(PROPOSER_PORT), "--threads", "2"]
        mode_data = {}
        # 1. isolated proposer
        MODE["name"] = "isolated_proposer"
        p = launch("proposer_iso", prop_base, PROPOSER_PORT, cv, mode="isolated_proposer")
        iso_prop = []
        for i, st in enumerate(fixture["steps"]):
            iso_prop.append(call_manager(st, step_index=i))
        stop_out = stop_services(); DATA["services"]["isolated_proposer"]["stop"] = stop_out
        DATA["requests"].append({"mode": "isolated_proposer", "responses": iso_prop}); save()
        MODE["name"] = "isolated_sidecar"
        sc_cmd = [sys.executable, "-I", "-B", str(IWD / "sidecar_qual.py"), str(IWD), str(SIDECAR_PORT), str(OUT / "placement_isolated.json")]
        p = launch("sidecar_iso", sc_cmd, SIDECAR_PORT, cv, digest=SIDECAR_DIGEST, mode="isolated_sidecar")
        iso_side = []
        for i, st in enumerate(fixture["steps"]):
            iso_side.append(call_sidecar(st, step_index=i))
        stop_out = stop_services(); DATA["services"]["isolated_sidecar"]["stop"] = stop_out
        DATA["requests"].append({"mode": "isolated_sidecar", "responses": iso_side}); save()
        # 2. co-resident order proposer->sidecar
        MODE["name"] = "co_ab"
        launch("proposer_ab", prop_base, PROPOSER_PORT, cv, mode="co_ab")
        sc_cmd_ab = [sys.executable, "-I", "-B", str(IWD / "sidecar_qual.py"), str(IWD), str(SIDECAR_PORT), str(OUT / "placement_ab.json")]
        launch("sidecar_ab", sc_cmd_ab, SIDECAR_PORT, cv, digest=SIDECAR_DIGEST, mode="co_ab")
        ab_prop = [call_manager(st, step_index=i) for i, st in enumerate(fixture["steps"])]
        ab_side = [call_sidecar(st, step_index=i) for i, st in enumerate(fixture["steps"])]
        # concurrent pair
        with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(call_manager, fixture["steps"][0], fixture["steps"][0]["seed"] + 1000003, 0)
            f2 = pool.submit(call_sidecar, fixture["steps"][0], 0)
            pair = {"ok": True}
            try:
                pair["proposer"] = f1.result(); pair["sidecar"] = f2.result()
            except Exception as exc:
                pair = {"ok": False, "error": repr(exc)}
        DATA["concurrent_pair"] = pair
        stop_out = stop_services(); DATA["services"]["co_ab"]["stop"] = stop_out
        DATA["requests"].append({"mode": "co_ab", "responses_proposer": ab_prop, "responses_sidecar": ab_side}); save()
        # 3. co-resident order sidecar->proposer
        MODE["name"] = "co_ba"
        sc_cmd_ba = [sys.executable, "-I", "-B", str(IWD / "sidecar_qual.py"), str(IWD), str(SIDECAR_PORT), str(OUT / "placement_ba.json")]
        launch("sidecar_ba", sc_cmd_ba, SIDECAR_PORT, cv, digest=SIDECAR_DIGEST, mode="co_ba")
        launch("proposer_ba", prop_base, PROPOSER_PORT, cv, mode="co_ba")
        ba_prop = [call_manager(st, step_index=i) for i, st in enumerate(fixture["steps"])]
        ba_side = [call_sidecar(st, step_index=i) for i, st in enumerate(fixture["steps"])]
        stop_out = stop_services(); DATA["services"]["co_ba"]["stop"] = stop_out
        DATA["requests"].append({"mode": "co_ba", "responses_proposer": ba_prop, "responses_sidecar": ba_side}); save()
        # comparisons
        modes = {
            "isolated": {"prop": iso_prop, "side": iso_side},
            "co_ab": {"prop": ab_prop, "side": ab_side},
            "co_ba": {"prop": ba_prop, "side": ba_side},
        }
        # Fallback evaluation per revised pre-spec (never drop/retry; report share/timings; >1% FAILs)
        per_mode = {}
        for mode, md in modes.items():
            n = len(md["side"]); nb = sum(1 for r in md["side"] if r.get("fallback"))
            per_mode[mode] = {"forecasts": n, "fallbacks": nb, "share": (nb / n) if n else 0.0,
                              "stop": ((nb / n) if n else 0.0) > FALLBACK_STOP_SHARE}
        total_n = sum(v["forecasts"] for v in per_mode.values())
        total_fb = sum(v["fallbacks"] for v in per_mode.values())
        non_ctx = [f for f in DATA.get("sidecar_fallbacks", []) if f.get("error_class") != "ContextOverflow"]
        DATA["fallback_summary"] = {
            "per_mode": per_mode, "total_forecasts": total_n, "total_fallbacks": total_fb,
            "share": (total_fb / total_n) if total_n else 0.0,
            "threshold": FALLBACK_STOP_SHARE,
            "stop": ((total_fb / total_n) if total_n else 0.0) > FALLBACK_STOP_SHARE,
            "all_sidecar_fallback_events": len(DATA.get("sidecar_fallbacks", [])),
            "non_context_overflow_errors": len(non_ctx),
            "fallback_timings_s": [f.get("seconds") for f in DATA.get("sidecar_fallbacks", [])],
            "rule": "non-200 sidecar reply follows production A1 fallback, is logged/counted and never retried; any fallback share >1% or any non-ContextOverflow error FAILs qualification",
        }
        save()
        prop_match = {}
        for other in ("co_ab", "co_ba"):
            per = []
            for i in range(8):
                a, b = modes["isolated"]["prop"][i], modes[other]["prop"][i]
                per.append({"step": i, "content_match": a["content_sha256"] == b["content_sha256"],
                            "prompt_tokens_match": a["prompt_tokens"] == b["prompt_tokens"],
                            "completion_tokens_match": a["completion_tokens"] == b["completion_tokens"]})
            prop_match[other] = per
        DATA["prop_matching"] = prop_match
        check(all(x["content_match"] and x["prompt_tokens_match"] and x["completion_tokens_match"] for v in prop_match.values() for x in v), "proposer response mismatch")
        side_match = {}
        for other in ("co_ab", "co_ba"):
            rows = []
            for i in range(8):
                a = [float(x) for x in modes["isolated"]["side"][i]["probs"]]; b = [float(x) for x in modes[other]["side"][i]["probs"]]
                diffs = [abs(x - y) for x, y in zip(a, b)]
                max_abs = max(diffs); l1 = sum(diffs)
                rows.append({"step": i, "max_abs": max_abs, "l1": l1, "argmax_match": a.index(max(a)) == b.index(max(b)),
                             "digest_match": modes["isolated"]["side"][i]["digest"] == modes[other]["side"][i]["digest"],
                             "version_match": modes["isolated"]["side"][i]["version"] == modes[other]["side"][i]["version"],
                             "fallback_isolated": bool(modes["isolated"]["side"][i].get("fallback")),
                             "fallback_other": bool(modes[other]["side"][i].get("fallback"))})
            side_match[other] = rows
        DATA["sidecar_matching"] = side_match
        check(all(x["max_abs"] <= 1e-5 and x["l1"] <= 1e-4 and x["argmax_match"] and x["digest_match"] and x["version_match"] for v in side_match.values() for x in v), "sidecar forecast tolerance mismatch")
        orders = [["K", "P", "L", "X"], ["X", "L", "P", "K"]]
        reps = {}
        for mode, md in modes.items():
            reps[mode] = {}
            for order in orders:
                key = "".join(order)
                reps[mode][key] = ledger_replay(fixture, md["prop"], md["side"], mode, order)
        checks = {}
        for order in orders:
            key = "".join(order)
            base = reps["isolated"][key]
            for other in ("co_ab", "co_ba"):
                for arm in order:
                    same_dec = base["arms"][arm]["decisions"] == reps[other][key]["arms"][arm]["decisions"]
                    same_led = base["arms"][arm]["ledger_sha256"] == reps[other][key]["arms"][arm]["ledger_sha256"]
                    checks[f"{key}:{arm}:{other}"] = {"decisions_match": same_dec, "ledger_match": same_led}
        DATA["decision_checks"] = checks
        DATA["replay_ledgers"] = {mode: {k: {arm: v["arms"][arm] for arm in v["arms"]} for k, v in d.items()} for mode, d in reps.items()}
        check(all(x["decisions_match"] and x["ledger_match"] for x in checks.values()), "decision/ledger mismatch")
        # timings and c
        def steady(vals):
            return [float(vals[i]["seconds"]) for i in range(1, 8)]
        tm = {"mean_by_mode": {}, "steady_seconds_by_mode": {}}
        for mode, md in modes.items():
            tm["steady_seconds_by_mode"][mode] = steady(md["prop"])
            tm["mean_by_mode"][mode] = sum(tm["steady_seconds_by_mode"][mode]) / 7.0
        ts = {"mean_by_mode": {}, "steady_seconds_by_mode": {}}
        for mode, md in modes.items():
            ts["steady_seconds_by_mode"][mode] = steady(md["side"])
            ts["mean_by_mode"][mode] = sum(ts["steady_seconds_by_mode"][mode]) / 7.0
        t_m = max(tm["mean_by_mode"].values()); t_s = max(ts["mean_by_mode"].values())
        worker_s = 32.27698792645242
        c_service = (20.0 * t_m + 3.0 * t_s + worker_s) / 3600.0
        startup_prop_s = float(DATA["services"]["isolated_proposer"]["proposer_iso"]["startup_s"])
        startup_side_s = float(DATA["services"]["isolated_sidecar"]["sidecar_iso"]["startup_s"])
        overhead_startup_h = (startup_prop_s + startup_side_s) / (4.0 * 3600.0)
        DATA["timing"] = {"manager": tm, "sidecar": ts, "t_m_used_s": t_m, "t_s_used_s": t_s,
                          "worker_s": worker_s, "expected_manager_calls": 20.0, "expected_sidecar_calls": 3.0,
                          "c_service_gpu_h_per_campaign": c_service,
                          "startup_proposer_isolated_s": startup_prop_s,
                          "startup_sidecar_isolated_s": startup_side_s,
                          "overhead_startup_gpu_h_per_campaign": overhead_startup_h,
                          "c_startup_only_gpu_h_per_campaign": c_service + overhead_startup_h,
                          "staging_s_note": "add staging_s from HTCondor input-transfer log: c = c_service + (staging_s + startup_prop_s + startup_side_s)/(4*3600)",
                          "steady_policy": "calls 2-8 mean; first call warm-up recorded separately",
                          "t_m_policy": "max of mode steady means (conservative)",
                          "t_s_policy": "max of mode steady means (conservative)",
                          "fallback_timings_s": [f.get("seconds") for f in DATA.get("sidecar_fallbacks", [])]}
        DATA["placements"] = {k: read_placement(OUT / f"placement_{k}.json") for k in ("isolated", "ab", "ba")}
        save()
        check(len(DATA.get("sidecar_fallbacks", [])) == 0,
              "sidecar fallback observed (share exceeds production 1% STOP on this 8-forecast workload)")
        check(len(non_ctx) == 0, "non-ContextOverflow sidecar error")
        check(not DATA["fallback_summary"]["stop"], "fallback share exceeds production 1% STOP")
        ok = True
    except BaseException:
        DATA["errors"].append(traceback.format_exc()[-3000:])
    finally:
        signal.alarm(0); STOP.set()
        if mon is not None:
            mon.join(timeout=8)
        try:
            extra = stop_services()
            if extra:
                DATA["cleanup_extra"] = extra
            if cv is not None:
                time.sleep(2); DATA["after"] = snapshot(cv)
                check(DATA["after"]["used"] <= DATA["initial"]["used"] + 256, "GPU memory not released")
            for mode in ("isolated_proposer", "isolated_sidecar", "co_ab", "co_ba"):
                rows = [s for s in SAMPLES if s.get("mode") == mode]
                if rows:
                    DATA["modes"].setdefault(mode, {}).update({"peak_gpu_mib": max(r["used_mib"] for r in rows),
                                                               "min_free_mib": min(r["free_mib"] for r in rows), "samples": len(rows)})
        except BaseException:
            DATA["errors"].append(traceback.format_exc()[-1500:])
        DATA["script_end_epoch"] = time.time(); DATA["script_runtime_s"] = DATA["script_end_epoch"] - DATA["script_start_epoch"]
        DATA["finished"] = utc()
        DATA["status"] = "PASS" if ok and not DATA["errors"] else "FAIL"
        save()
    return 0 if DATA["status"] == "PASS" else 2

if __name__ == "__main__":
    sys.exit(main())
