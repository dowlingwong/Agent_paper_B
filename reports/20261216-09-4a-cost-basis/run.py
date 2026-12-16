import hashlib, json, math, os, subprocess, sys, time, traceback, urllib.error, urllib.request
from pathlib import Path

ROOT = Path("/tmp/pbc-20261216-09-l40s-prefill-decode")
BIN = "/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server"
MODEL = "/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf"
EXPECT_BIN = "1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609"
EXPECT_MODEL = "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75"
PORT = 18163
THREADS = 16
MAX_TOKENS = 139
TARGET_PROMPT_TOKENS = {"mean": 1408, "p95": 2591}
PROC = None
LOGF = None

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()

def smi_gpu():
    return subprocess.check_output(["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used,memory.free", "--format=csv,noheader"]).decode()

def smi_apps():
    return subprocess.check_output(["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory", "--format=csv,noheader"]).decode()

def gpu_free_mib(index):
    out = subprocess.check_output(["nvidia-smi", "--query-gpu=index,memory.free", "--format=csv,noheader,nounits"]).decode()
    for line in out.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2 and parts[0] == str(index):
            return int(parts[1])
    raise RuntimeError("could not read GPU free memory")

def snap(name):
    (ROOT / name).write_text(
        "host=" + subprocess.check_output(["hostname"]).decode().strip()
        + " utc=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n"
        + smi_gpu() + smi_apps()
    )

def main():
    global PROC, LOGF
    ROOT.mkdir(parents=True, exist_ok=True)
    t_start = time.time()
    snap("before.txt")
    bsha = sha256_file(BIN)
    msha = sha256_file(MODEL)
    if bsha != EXPECT_BIN:
        raise RuntimeError(f"llama-server sha mismatch: {bsha}")
    if msha != EXPECT_MODEL:
        raise RuntimeError(f"model sha mismatch: {msha}")
    free0 = gpu_free_mib(0)
    free1 = gpu_free_mib(1)
    if free0 < 23608:
        raise RuntimeError(f"L40S0 free memory {free0} MiB below required 23608 MiB; refusing start")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    env = os.environ.copy()
    env["CUDA_VISIBLE_DEVICES"] = "0"
    env["OMP_NUM_THREADS"] = str(THREADS)
    for k in list(env):
        if k.startswith("LLAMA_ARG_") or k == "LLAMA_API_KEY":
            env.pop(k, None)
    cmd = [
        BIN, "-m", MODEL, "--alias", "gemma4_31b",
        "-c", "32768", "-ngl", "999", "-np", "1", "--jinja",
        "--chat-template-kwargs", '{"enable_thinking":false}',
        "--cache-type-k", "q8_0", "--cache-type-v", "q8_0", "--no-webui",
        "--host", "127.0.0.1", "--port", str(PORT), "--threads", str(THREADS),
    ]
    (ROOT / "proposer.argv.json").write_text(json.dumps(cmd, indent=1) + "\n")
    LOGF = (ROOT / "llama-server.log").open("w")
    proc = None
    try:
        t_load0 = time.perf_counter()
        proc = subprocess.Popen(cmd, stdout=LOGF, stderr=subprocess.STDOUT, env=env, cwd=str(ROOT))
        PROC = proc
        (ROOT / "server.pid").write_text(str(proc.pid) + "\n")
        ready = False
        deadline = time.time() + 420
        while time.time() < deadline:
            try:
                with opener.open(f"http://127.0.0.1:{PORT}/health", timeout=3) as r:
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
        t_load = time.perf_counter() - t_load0
        snap("loaded.txt")

        def tokenize_count(text):
            req = urllib.request.Request(
                f"http://127.0.0.1:{PORT}/tokenize",
                data=json.dumps({"content": text}).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=120) as r:
                obj = json.loads(r.read().decode())
            toks = obj.get("tokens")
            if not isinstance(toks, list):
                raise RuntimeError("tokenize did not return tokens list")
            return len(toks)

        block = (
            "Synthetic campaign history line. Node synthetic_task. "
            "Budget trial synthetic of 20. Incumbent synthetic configuration. "
            "Recent edit synthetic outcome. Propose the next edit.\n"
        )
        base_tokens = tokenize_count(block)
        if base_tokens <= 0:
            raise RuntimeError("block tokenization failed")

        def build_content(target_content_tokens):
            repeats = max(1, target_content_tokens // base_tokens + 2)
            text = block * repeats
            lo, hi = 0, len(text)
            while lo < hi:
                mid = (lo + hi + 1) // 2
                c = tokenize_count(text[:mid])
                if c <= target_content_tokens:
                    lo = mid
                else:
                    hi = mid - 1
            return text[:lo], tokenize_count(text[:lo])

        def chat_body(messages, max_tokens):
            return {
                "model": "gemma4_31b",
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": 0,
                "seed": 0,
                "cache_prompt": False,
            }

        def request(messages, max_tokens, label):
            body = chat_body(messages, max_tokens)
            wall0 = time.perf_counter()
            req = urllib.request.Request(
                f"http://127.0.0.1:{PORT}/v1/chat/completions",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with opener.open(req, timeout=900) as r:
                resp = json.loads(r.read().decode())
            wall = time.perf_counter() - wall0
            usage = resp.get("usage", {})
            timings = resp.get("timings", {})
            choice = (resp.get("choices") or [{}])[0]
            content = (choice.get("message") or {}).get("content", "")
            rec = {
                "label": label,
                "max_tokens": max_tokens,
                "wall_s": wall,
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
                "finish_reason": choice.get("finish_reason"),
                "content_sha256": sha256_bytes(content.encode()),
                "content_chars": len(content),
                "timings": timings,
            }
            print("TRIAL " + json.dumps(rec, sort_keys=True), flush=True)
            return rec

        # Warmup: tiny request to calibrate chat-template prompt-token overhead.
        warm_content, warm_ctoks = build_content(100)
        warm_msgs = [
            {"role": "system", "content": "You are an automated research proposer. Return one proposed edit only."},
            {"role": "user", "content": warm_content + "\nReturn the next proposed edit as a detailed JSON object of at least 600 characters."},
        ]
        warm = request(warm_msgs, 1, "warmup")
        overhead = warm["prompt_tokens"] - warm_ctoks
        if overhead < 0:
            raise RuntimeError(f"unexpected negative overhead {overhead}")

        # Build two synthetic prompts sized to hit the target prompt-token lengths.
        prompt_sets = {}
        for name, target in TARGET_PROMPT_TOKENS.items():
            content, ctoks = build_content(target - overhead)
            msgs = [
                {"role": "system", "content": "You are an automated research proposer. Return one proposed edit only."},
                {"role": "user", "content": content + "\nReturn the next proposed edit as a detailed JSON object of at least 600 characters."},
            ]
            prompt_sets[name] = {"target_prompt_tokens": target, "content_tokens": ctoks, "overhead": overhead, "messages": msgs, "content_chars": len(content)}

        trials = []
        for name in ("mean", "p95"):
            for i in range(3):
                rec = request(prompt_sets[name]["messages"], MAX_TOKENS, f"{name}-{i+1}")
                rec["target_prompt_tokens"] = TARGET_PROMPT_TOKENS[name]
                trials.append(rec)

        t_end = time.time()
        wall_s = t_end - t_start
        # Summarize measured trials (exclude warmup).
        summary = {}
        for name in ("mean", "p95"):
            rs = [t for t in trials if t["label"].startswith(name + "-")]
            def vals(key, sub=None):
                out = []
                for t in rs:
                    v = t.get("timings", {}).get(sub) if sub else t.get(key)
                    if isinstance(v, (int, float)) and math.isfinite(v):
                        out.append(float(v))
                return out
            def med(xs):
                return sorted(xs)[len(xs)//2] if len(xs) % 2 else (sorted(xs)[len(xs)//2-1] + sorted(xs)[len(xs)//2]) / 2
            summary[name] = {
                "target_prompt_tokens": TARGET_PROMPT_TOKENS[name],
                "requests": len(rs),
                "prompt_tokens": [t["prompt_tokens"] for t in rs],
                "completion_tokens": [t["completion_tokens"] for t in rs],
                "finish_reason": [t["finish_reason"] for t in rs],
                "wall_s_median": med([t["wall_s"] for t in rs]),
                "wall_s_mean": sum(t["wall_s"] for t in rs) / len(rs),
                "prefill_tokens_per_second_median": med(vals(None, "prompt_per_second")) if vals(None, "prompt_per_second") else None,
                "decode_tokens_per_second_median": med(vals(None, "predicted_per_second")) if vals(None, "predicted_per_second") else None,
                "timings_prompt_n": [t["timings"].get("prompt_n") for t in rs],
                "timings_predicted_n": [t["timings"].get("predicted_n") for t in rs],
                "timings_prompt_ms": [t["timings"].get("prompt_ms") for t in rs],
                "timings_predicted_ms": [t["timings"].get("predicted_ms") for t in rs],
            }
        out = {
            "schema": "pb_t09_l40s_prefill_decode/v1",
            "task": "compute/20261216-09",
            "pins": {"llama_server": BIN, "llama_server_sha256": bsha, "model": MODEL, "model_sha256": msha,
                     "ctx": 32768, "ngl": 999, "np": 1, "jinja": True, "thinking": False,
                     "cache_k": "q8_0", "cache_v": "q8_0", "threads": THREADS, "port": PORT},
            "gpu_free_mib_before": {"0": free0, "1": free1},
            "required_free_mib_proposer_card": 23608,
            "load_s": t_load,
            "warmup": warm,
            "warm_content_tokens": warm_ctoks,
            "chat_template_overhead_tokens": overhead,
            "prompt_sets": {k: {kk: vv for kk, vv in v.items() if kk != "messages"} for k, v in prompt_sets.items()},
            "trials": trials,
            "summary": summary,
            "wall_start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t_start)),
            "wall_end_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t_end)),
            "wall_s": wall_s,
            "wall_hours": wall_s / 3600.0,
            "pair_hours_wall": wall_s / 3600.0,
            "gpu_hours_on_pair_2cards": 2.0 * wall_s / 3600.0,
        }
        (ROOT / "measurement.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
        print("SUMMARY " + json.dumps(summary, sort_keys=True), flush=True)
        return 0
    finally:
        try:
            if proc is not None:
                proc.terminate()
                try:
                    proc.wait(timeout=30)
                except Exception:
                    proc.kill()
                    proc.wait(timeout=10)
        except Exception:
            pass
        try:
            LOGF.close()
        except Exception:
            pass
        time.sleep(2)
        snap("after_stop.txt")

if __name__ == "__main__":
    try:
        rc = main()
        (ROOT / "STATUS").write_text(f"DONE rc={rc} utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
        raise SystemExit(rc)
    except BaseException as exc:
        try:
            if PROC is not None:
                PROC.terminate()
                try:
                    PROC.wait(timeout=20)
                except Exception:
                    PROC.kill()
        except Exception:
            pass
        try:
            time.sleep(2)
            snap("after_stop.txt")
        except Exception:
            pass
        (ROOT / "STATUS").write_text(f"FAILED {type(exc).__name__}: {exc} utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
        traceback.print_exc()
        raise
