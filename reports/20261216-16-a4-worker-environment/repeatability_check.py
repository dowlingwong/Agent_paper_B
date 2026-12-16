#!/home/dwong/anaconda3/bin/python3
"""Synthetic-prompt repeatability check on the pinned L40S proposer (tier 2, no study prompt).

Starts the pinned proposer llama-server on L40S 0 under the pinned service-start
free-memory floor, verifies process identity and file hashes, builds a synthetic
campaign-shaped prompt of about 1,400 tokens, sends the same request three times
at the pinned temperature 0.2 with >=100 completion tokens, reports whether the
outputs are equal and the first differing token when not, then stops the server.
Budget ceiling: 0.15 pair-hours.  No study task, roster seed, model scoring,
campaign or audit is used.
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path("/ceph/dwong/pbc-20261216-16-a4")
OUT = ROOT / "repeatability/pbc-20261216-16-repeatability"
PINS = json.loads((ROOT / "pins-full.json").read_text())
PROPOSER_UUID = PINS["memory"]["proposer_gpu_uuid"]
SIDECAR_UUID = PINS["memory"]["sidecar_gpu_uuid"]
FLOOR_MIB = float(PINS["memory"]["proposer_min_free_mib"])
TEMPERATURE = float(PINS["d3"]["proposer"]["temperature"])
MODEL_ALIAS = PINS["d3"]["proposer"]["alias"]
SERVER_PATH = PINS["runtime"]["proposer_server_path"]
MODEL_PATH = PINS["runtime"]["proposer_model_path"]
SERVER_SHA = PINS["d3"]["route"]["llama_server_sha256"]
MODEL_SHA = PINS["d3"]["proposer"]["model_sha256"]
ARGV = [str(x) for x in PINS["d3"]["route"]["server_argv"]]
PORT = 18087
BASE = f"http://127.0.0.1:{PORT}"
BUDGET_PAIR_HOURS = 0.15
SEED = 12345
MAX_TOKENS = 160


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iso_now():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def write_json(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, allow_nan=False) + "\n")


def gpu_state():
    gpu = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=index,uuid,name,memory.used,memory.free,memory.total,driver_version",
         "--format=csv,noheader"], text=True)
    apps = subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
         "--format=csv,noheader"], text=True)
    rows = {}
    for line in gpu.splitlines():
        if not line.strip():
            continue
        idx, uuid, name, used, free, total, driver = [x.strip() for x in line.split(",")]
        rows[uuid] = {"index": int(idx), "uuid": uuid, "model": name,
                      "used_mib": int(used.split()[0]), "free_mib": int(free.split()[0]),
                      "total_mib": int(total.split()[0]), "driver": driver}
    processes = []
    for line in apps.splitlines():
        if not line.strip():
            continue
        uuid, pid, pname, used = [x.strip() for x in line.split(",")]
        processes.append({"gpu_uuid": uuid, "pid": int(pid), "process_name": pname,
                          "used_mib": int(used.split()[0])})
    return {"utc": iso_now(), "gpus": rows, "processes": processes}


class NoProxy(urllib.request.ProxyHandler):
    pass


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def http_json(url, payload=None, timeout=120):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers,
                                 method="POST" if payload is not None else "GET")
    with OPENER.open(req, timeout=timeout) as resp:
        raw = resp.read()
    return json.loads(raw.decode("utf-8"))


def try_http_json(url, payload=None, timeout=60):
    try:
        return True, http_json(url, payload, timeout)
    except urllib.error.HTTPError as exc:
        body = ""
        try:
            body = exc.read().decode("utf-8", "replace")[:500]
        except Exception:
            pass
        return False, {"http_status": exc.code, "body": body}
    except Exception as exc:
        return False, {"error": f"{type(exc).__name__}: {exc}"}


def build_messages(history_lines):
    system = (
        "You are a synthetic engineering test assistant. This is not a real research task "
        "and contains no study instance, label or evaluation data. Follow the output format "
        "instruction exactly."
    )
    head = [
        "Synthetic campaign-shaped prompt for an engineering repeatability check.",
        "Node: synthetic_cpu_node (synthetic family; 0 rows, 0 features, 0 classes, minority share 0.000)",
        "Metric: synthetic_score (higher is better); noise level sigma_node = 0.0100",
        "Memory: append_only_summary",
        "Budget: trial 5; worker runs used 4 of 20",
        "Incumbent configuration (active keys): ALPHA=1e-4, BATCH_SIZE=64, HIDDEN_UNITS=32",
        "Incumbent metric: 0.900000; recorded gain since the first valid trial: z = +0.00",
        "History (oldest first):",
    ]
    tail = [
        "Proposal:",
        "ALPHA: 1e-4 -> 4.5e-05 (file synthetic_train.py)",
        "Question: how much will this proposed edit change the synthetic validation metric?",
        "Output instruction (mandatory): output a single line of space-separated integers starting at 1 "
        "and increasing by 1 without stopping, until the generation limit is reached. Do not use JSON, "
        "punctuation, explanations or a newline before the limit.",
    ]
    user = "\n".join(head + list(history_lines) + tail)
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def history_pool(n):
    lines = []
    for i in range(n):
        val = 1e-4 * (1 + (i % 11) * 0.05)
        lines.append(
            f"t{i + 1}: ALPHA {val:.6g} -> {val * 0.9:.6g}; keep, z {(i % 7 - 3) * 0.05:+.2f}; "
            f"note synthetic history row {i + 1} with no study data"
        )
    return lines


def token_count(messages):
    ok, tpl = try_http_json(BASE + "/apply-template", {"messages": messages})
    if ok and isinstance(tpl, dict) and isinstance(tpl.get("prompt"), str):
        ok2, tok = try_http_json(BASE + "/tokenize", {"content": tpl["prompt"]})
        if ok2 and isinstance(tok, dict) and isinstance(tok.get("tokens"), list):
            return len(tok["tokens"]), "apply-template+tokenize", tpl["prompt"]
    text = "\n".join(m["role"] + ": " + m["content"] for m in messages)
    ok2, tok = try_http_json(BASE + "/tokenize", {"content": text})
    if ok2 and isinstance(tok, dict) and isinstance(tok.get("tokens"), list):
        return len(tok["tokens"]), "fallback_content_tokenize", text
    return None, "unavailable", text


def choose_prompt(target=1400):
    best = None
    for n in range(0, 120):
        msgs = build_messages(history_pool(n))
        count, how, rendered = token_count(msgs)
        if count is None:
            raise RuntimeError(f"cannot tokenize synthetic prompt: {how}")
        cand = {"history_lines": n, "prompt_tokens_tokenizer": count, "tokenizer_method": how,
                "messages": msgs, "rendered_prompt_sha256": hashlib.sha256(rendered.encode()).hexdigest()}
        if best is None or abs(count - target) < abs(best["prompt_tokens_tokenizer"] - target):
            best = cand
        if 1300 <= count <= 1500 and abs(count - target) <= 60:
            return cand
    return best


def process_identity(pid):
    exe = os.readlink(f"/proc/{pid}/exe")
    argv = [p.decode("utf-8", "surrogateescape") for p in Path(f"/proc/{pid}/cmdline").read_bytes().split(b"\0") if p]
    stat = Path(f"/proc/{pid}/stat").read_text()
    rest = stat[stat.rindex(")") + 2:].split()
    return {"pid": pid, "state": rest[0], "start_time": int(rest[19]), "exe": exe, "argv": argv}


def listener_pids(port):
    text = subprocess.run(["ss", "-ltnp", f"sport = :{port}"], capture_output=True, text=True, check=False).stdout
    pids = []
    import re
    for line in text.splitlines():
        for m in re.finditer(r"pid=(\d+)", line):
            pids.append(int(m.group(1)))
    return sorted(set(pids))


def tokenize_content(content):
    ok, tok = try_http_json(BASE + "/tokenize", {"content": content, "with_pieces": True})
    if ok and isinstance(tok, dict) and isinstance(tok.get("tokens"), list):
        pieces = tok.get("pieces")
        if isinstance(pieces, list):
            return [int(t) for t in tok["tokens"]], pieces, "with_pieces"
        return [int(t) for t in tok["tokens"]], None, "tokens_only"
    ok, tok = try_http_json(BASE + "/tokenize", {"content": content})
    if ok and isinstance(tok, dict) and isinstance(tok.get("tokens"), list):
        return [int(t) for t in tok["tokens"]], None, "tokens_only"
    return None, None, f"tokenize_failed:{tok}"


def detokenize_one(token_id):
    ok, res = try_http_json(BASE + "/detokenize", {"tokens": [token_id]})
    if ok and isinstance(res, dict) and isinstance(res.get("content"), str):
        return res["content"]
    return None


def main():
    if OUT.exists():
        print(f"STOP: output directory already exists: {OUT}", flush=True)
        return 3
    OUT.mkdir(parents=True, mode=0o700)
    started = time.time()
    result = {
        "schema": "paperb_a4_proposer_repeatability/v1",
        "task": "compute/20261216-16",
        "tier": 2,
        "engineering": True,
        "status": "STARTED",
        "started_utc": iso_now(),
        "pins_sha256": sha256_file(ROOT / "pins-full.json"),
        "server_path": SERVER_PATH,
        "server_sha256_expected": SERVER_SHA,
        "model_path": MODEL_PATH,
        "model_sha256_expected": MODEL_SHA,
        "golden_prompt": "synthetic campaign-shaped prompt, about 1,400 tokens, no study data",
        "temperature": TEMPERATURE,
        "seed": SEED,
        "max_tokens": MAX_TOKENS,
        "cache_prompt": False,
        "budget_pair_hours": BUDGET_PAIR_HOURS,
    }
    proc = None
    logf = None
    try:
        result["gpu_before"] = gpu_state()
        before = result["gpu_before"]["gpus"]
        if PROPOSER_UUID not in before:
            raise RuntimeError("pinned proposer GPU UUID missing")
        free = before[PROPOSER_UUID]["free_mib"]
        result["proposer_free_mib_before"] = free
        result["floor_mib"] = FLOOR_MIB
        if free < FLOOR_MIB:
            raise RuntimeError(f"proposer free {free} MiB below floor {FLOOR_MIB} MiB")
        if listener_pids(PORT):
            raise RuntimeError(f"port {PORT} already has a listener before start: {listener_pids(PORT)}")
        if argv_has_port(ARGV) is not None and argv_has_port(ARGV) != PORT:
            raise RuntimeError("pinned argv port differs from 18087")
        env = os.environ.copy()
        env["CUDA_VISIBLE_DEVICES"] = "0"
        env["OMP_NUM_THREADS"] = "16"
        for k in list(env):
            if k.startswith("LLAMA_ARG_") or k == "LLAMA_API_KEY":
                env.pop(k, None)
        logf = (OUT / "llama-server.log").open("w")
        t0 = time.perf_counter()
        proc = subprocess.Popen(ARGV, stdout=logf, stderr=subprocess.STDOUT, env=env, cwd=str(OUT))
        result["own_pid"] = proc.pid
        ready = False
        deadline = time.time() + 300
        while time.time() < deadline:
            try:
                h = http_json(BASE + "/health", timeout=3)
                if h.get("status") == "ok":
                    ready = True
                    break
            except Exception:
                pass
            if proc.poll() is not None:
                break
            time.sleep(0.5)
        if not ready:
            raise RuntimeError(f"proposer did not become ready; rc={proc.poll()}")
        result["server_load_s"] = time.perf_counter() - t0
        pids = listener_pids(PORT)
        if len(pids) != 1 or pids[0] != proc.pid:
            raise RuntimeError(f"listener pids {pids} differ from own pid {proc.pid}")
        ident = process_identity(proc.pid)
        server_sha = sha256_file(SERVER_PATH)
        model_sha = sha256_file(MODEL_PATH)
        ok_ident = (Path(ident["exe"]).resolve() == Path(SERVER_PATH).resolve()
                    and Path(ident["argv"][0]).resolve() == Path(SERVER_PATH).resolve()
                    and any(ident["argv"][i] in ("-m", "--model") and i + 1 < len(ident["argv"])
                            and Path(ident["argv"][i + 1]).resolve() == Path(MODEL_PATH).resolve()
                            for i in range(len(ident["argv"])))
                    and server_sha == SERVER_SHA and model_sha == MODEL_SHA)
        result["process"] = ident
        result["server_sha256"] = server_sha
        result["model_sha256"] = model_sha
        result["process_and_hash_ok"] = ok_ident
        if not ok_ident:
            raise RuntimeError("proposer process identity or pinned hash check failed")
        result["health"] = h

        prompt = choose_prompt(1400)
        result["prompt"] = {
            "history_lines": prompt["history_lines"],
            "tokenizer_method": prompt["tokenizer_method"],
            "prompt_tokens_tokenizer": prompt["prompt_tokens_tokenizer"],
            "rendered_prompt_sha256": prompt["rendered_prompt_sha256"],
            "messages": prompt["messages"],
        }
        if not (1200 <= prompt["prompt_tokens_tokenizer"] <= 1600):
            raise RuntimeError(f"synthetic prompt token count {prompt['prompt_tokens_tokenizer']} not about 1400")

        calls = []
        body = {
            "model": MODEL_ALIAS,
            "messages": prompt["messages"],
            "temperature": TEMPERATURE,
            "seed": SEED,
            "max_tokens": MAX_TOKENS,
            "cache_prompt": False,
        }
        (OUT / "request.json").write_text(json.dumps(body, indent=1, sort_keys=True) + "\n")
        for i in range(1, 4):
            t = time.perf_counter()
            resp = http_json(BASE + "/v1/chat/completions", body, timeout=180)
            wall = time.perf_counter() - t
            choice = (resp.get("choices") or [{}])[0]
            content = (choice.get("message") or {}).get("content") or ""
            usage = resp.get("usage") or {}
            call = {
                "call": i,
                "wall_s": wall,
                "finish_reason": choice.get("finish_reason"),
                "usage": usage,
                "content_sha256": hashlib.sha256(content.encode()).hexdigest(),
                "content_length": len(content),
                "content": content,
                "timings": resp.get("timings"),
            }
            calls.append(call)
            write_json(OUT / f"call-{i}.json", {"request": body, "response": resp})
            print(json.dumps({"call": i, "wall_s": wall, "finish_reason": call["finish_reason"],
                              "usage": usage, "content_sha256": call["content_sha256"],
                              "content_length": len(content)}, sort_keys=True), flush=True)
        result["calls"] = calls
        contents = [c["content"] for c in calls]
        all_equal = len(set(contents)) == 1
        completion_tokens = [int((c["usage"] or {}).get("completion_tokens") or 0) for c in calls]
        prompt_tokens = [int((c["usage"] or {}).get("prompt_tokens") or 0) for c in calls]
        first_diff = None
        token_sequences = []
        pieces_sequences = []
        tokenization_method = []
        for content in contents:
            ids, pieces, how = tokenize_content(content)
            token_sequences.append(ids)
            pieces_sequences.append(pieces)
            tokenization_method.append(how)
        if not all_equal and all(t is not None for t in token_sequences):
            n = min(len(t) for t in token_sequences)
            idx = next((j for j in range(n) if len({t[j] for t in token_sequences}) > 1), None)
            if idx is None:
                # one sequence is a prefix of another
                idx = n if len({len(t) for t in token_sequences}) > 1 else None
            if idx is not None and idx < n:
                ids_at = [t[idx] for t in token_sequences]
                pieces_at = []
                for k, ids in enumerate(token_sequences):
                    p = pieces_sequences[k][idx] if pieces_sequences[k] and idx < len(pieces_sequences[k]) else None
                    if p is None:
                        p = detokenize_one(ids[idx])
                    pieces_at.append(p)
                first_diff = {"token_index": idx, "token_ids": ids_at, "token_pieces": pieces_at}
            else:
                first_diff = {"token_index": idx, "note": "one token sequence is a prefix of another",
                              "token_lengths": [len(t) for t in token_sequences]}
        result["repeatability"] = {
            "all_equal": all_equal,
            "distinct_outputs": len(set(contents)),
            "content_sha256s": [c["content_sha256"] for c in calls],
            "completion_tokens": completion_tokens,
            "prompt_tokens": prompt_tokens,
            "at_least_100_completion_tokens": all(x >= 100 for x in completion_tokens),
            "tokenization_methods": tokenization_method,
            "token_lengths": [None if t is None else len(t) for t in token_sequences],
            "first_differing_token": first_diff,
            "first_character_difference": None if all_equal else first_char_diff(contents),
        }
        result["status"] = "DONE"
        return 0
    except BaseException as exc:
        import traceback
        result["status"] = "FAILED"
        result["error"] = f"{type(exc).__name__}: {exc}"
        result["traceback"] = traceback.format_exc()
        print(json.dumps({"status": "FAILED", "error": result["error"]}, sort_keys=True), flush=True)
        return 1
    finally:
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
        if logf is not None:
            try:
                logf.close()
            except Exception:
                pass
        time.sleep(2)
        try:
            result["gpu_after_stop"] = gpu_state()
            result["own_pid_present_after_stop"] = any(p["pid"] == result.get("own_pid")
                                                       for p in result["gpu_after_stop"]["processes"])
            result["port_listeners_after_stop"] = listener_pids(PORT)
        except Exception as exc:
            result["after_stop_error"] = f"{type(exc).__name__}: {exc}"
        result["ended_utc"] = iso_now()
        result["wall_seconds"] = time.time() - started
        result["pair_hours"] = result["wall_seconds"] / 3600.0
        result["within_budget"] = result["pair_hours"] <= BUDGET_PAIR_HOURS
        write_json(OUT / "result.json", result)
        sums = {}
        for path in sorted(OUT.rglob("*")):
            if path.is_file() and path.name not in ("SHA256SUMS", "SHA256SUMS.tmp"):
                sums[path.relative_to(OUT).as_posix()] = sha256_file(path)
        (OUT / "SHA256SUMS").write_text("".join(f"{d}  {r}\n" for r, d in sorted(sums.items())))
        (OUT / "STATUS").write_text(
            f"status={result['status']} rc={0 if result['status'] == 'DONE' else 1} "
            f"utc={result['ended_utc']} pair_hours={result['pair_hours']}\n")
        print(json.dumps({"status": result["status"], "pair_hours": result["pair_hours"],
                          "within_budget": result["within_budget"],
                          "repeatability": result.get("repeatability")}, sort_keys=True), flush=True)


def argv_has_port(argv):
    if "--port" in argv and argv.index("--port") + 1 < len(argv):
        try:
            return int(argv[argv.index("--port") + 1])
        except ValueError:
            return None
    return None


def first_char_diff(contents):
    base = contents[0]
    for idx, ch in enumerate(base):
        for other in contents[1:]:
            if idx >= len(other) or other[idx] != ch:
                return {"index": idx, "base_char": ch,
                        "other_chars": [None if idx >= len(o) else o[idx] for o in contents[1:]]}
    if len({len(c) for c in contents}) > 1:
        return {"index": min(len(c) for c in contents), "note": "length differs"}
    return None


if __name__ == "__main__":
    raise SystemExit(main())
