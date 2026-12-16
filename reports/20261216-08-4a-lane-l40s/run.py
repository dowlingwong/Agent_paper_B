import hashlib
import json
import math
import os
import resource
import signal
import statistics
import subprocess
import sys
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

OUT = Path("/tmp/pbc-20261216-08-l40s-lane-20261216a")
SRC = Path("/tmp/pbc-20261216-06-4a-lane-check/src")
ROSTER = Path("/ceph/dwong/qwen4_20261206/roster-decision-20261207")
SIDECAR_ROOT = Path("/ceph/dwong/paperb_arms_frozen_20261208/artefacts")
A5_BASE = Path("/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/qwen3.5-4b-base")
BIN = "/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server"
MODEL = "/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf"
PROPOSER_PORT = 18162
PROMPT_TARGET_TOKENS = 32300
MAX_TOKENS = 256
THREADS = 16
EXPECT_MANIFEST = "dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b"
EXPECT_INPUTS = "6e9f43553195db6a3501eec07e3081779c908d06bad67a271bf8b5e902664580"
EXPECT_FIRST64 = None
RECORD_SHA = "4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178"
SIDECAR = None
PROC = None


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def smi_gpu():
    return subprocess.check_output(
        ["nvidia-smi", "--query-gpu=index,uuid,name,memory.total,memory.used,memory.free", "--format=csv,noheader"]
    ).decode()


def smi_apps():
    return subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=gpu_uuid,pid,process_name,used_memory", "--format=csv,noheader"]
    ).decode()


def snap(name):
    (OUT / name).write_text(
        "host=" + subprocess.check_output(["hostname"]).decode().strip()
        + " utc=" + time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + "\n"
        + smi_gpu() + smi_apps()
    )


class NoFallback:
    version = "no-fallback"
    digest = "no-fallback"

    def forecast(self, row):
        raise RuntimeError("sidecar fallback is forbidden in this engineering check")


def main():
    global SIDECAR, PROC
    sys.path.insert(0, str(SRC))
    snap("before.txt")
    manifest_sha = sha256_file(ROSTER / "manifest.json")
    inputs_sha = sha256_file(ROSTER / "dev.inputs.jsonl")
    if manifest_sha != EXPECT_MANIFEST:
        raise RuntimeError(f"manifest sha mismatch {manifest_sha}")
    if inputs_sha != EXPECT_INPUTS:
        raise RuntimeError(f"dev.inputs sha mismatch {inputs_sha}")
    raw_lines = (ROSTER / "dev.inputs.jsonl").read_text().splitlines()
    if len(raw_lines) != 181:
        raise RuntimeError(f"expected 181 dev input rows, got {len(raw_lines)}")
    first64_lines = raw_lines[:64]
    first64_path = OUT / "dev.inputs.first64.jsonl"
    first64_path.write_text("\n".join(first64_lines) + "\n")
    first64_sha = sha256_file(first64_path)
    rows = [json.loads(line) for line in first64_lines]
    if any("target" in r or "y" in r for r in rows):
        raise RuntimeError("unexpected target field in dev inputs")

    import numpy as np
    from r1.c3 import d3c_sidecar as C
    from r1.c3 import rules
    from r1.c3 import d3_sidecar as DS
    from r1.c3.arms import TAU_FLOOR_Z
    from r1.c3.labels import moments
    from r1.c3.train.types import BIN_OPTIONS, QUESTION

    for i, r in enumerate(rows):
        p = r["prompt"]
        if tuple(p["options"]) != tuple(BIN_OPTIONS) or p["question"] != QUESTION:
            raise RuntimeError(f"row {i} prompt question/options differ from canonical defaults")

    t0 = time.perf_counter()
    dep = C.bind_d3c_a5(
        record_path=SRC / "docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md",
        record_sha256=RECORD_SHA,
        artifacts=SIDECAR_ROOT,
        base=A5_BASE,
        host_config=SRC / "r1/scripts/configs/trackp_ada_v1.json",
        manifest_path=SRC / "docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json",
    )
    t1 = time.perf_counter()
    sidecar = C.serve(dep)
    SIDECAR = sidecar
    t2 = time.perf_counter()
    url = sidecar.start("127.0.0.1", 0)
    health = C.check_health(dep, url)
    snap("sidecar_loaded.txt")
    bind_info = {
        "code_commit": subprocess.check_output(["git", "-C", str(SRC), "rev-parse", "HEAD"]).decode().strip(),
        "code_status": subprocess.check_output(["git", "-C", str(SRC), "status", "--porcelain"]).decode().strip(),
        "record_sha256": RECORD_SHA,
        "deployment_digest": dep.digest,
        "deployment_version": dep.version,
        "bind_s": t1 - t0,
        "load_s": t2 - t1,
        "url": url,
        "health": health,
    }
    prior = C.make_prior(dep, url, NoFallback())

    # Item 1: repeatability on first 64 dev input rows, twice each.
    row_records = []
    for idx, r in enumerate(rows):
        p = r["prompt"]
        model_row = {
            "node": r["node"],
            "features": {},
            "prompt": {"state": p["state"], "proposal": p["proposal"]},
        }
        body_sha = sha256_bytes(DS._body(model_row))
        f1 = prior.forecast(model_row)
        f2 = prior.forecast(model_row)
        if f1.fallback is not None or f2.fallback is not None:
            raise RuntimeError(f"unexpected fallback on row {idx}")
        p1 = [float(x) for x in f1.probs]
        p2 = [float(x) for x in f2.probs]
        diffs = [abs(a - b) for a, b in zip(p1, p2)]
        row_records.append({
            "row_index": idx,
            "proposal_id": r["proposal_id"],
            "instance": r["instance"],
            "node": r["node"],
            "prompt_state_sha256": sha256_bytes(p["state"].encode()),
            "prompt_proposal_sha256": sha256_bytes(p["proposal"].encode()),
            "request_body_sha256": body_sha,
            "probs_1": p1,
            "probs_2": p2,
            "max_abs_diff": max(diffs),
            "mean_abs_diff": statistics.fmean(diffs),
            "latency_s_1": f1.latency_s,
            "latency_s_2": f2.latency_s,
            "sidecar_compute_s_1": f1.info.get("sidecar_compute_s"),
            "sidecar_compute_s_2": f2.info.get("sidecar_compute_s"),
            "version": f1.version,
            "digest": f1.digest,
        })

    all_diffs = []
    per_row_max = []
    for rec in row_records:
        all_diffs.extend(abs(a - b) for a, b in zip(rec["probs_1"], rec["probs_2"]))
        per_row_max.append(rec["max_abs_diff"])
    bin0_first = [rec["probs_1"][0] for rec in row_records]
    bin0_second = [rec["probs_2"][0] for rec in row_records]

    def execute_decision(probs):
        arr = np.asarray(probs, dtype=float)
        pi, mu, tau = moments(arr, 1.0, tau_floor_z=TAU_FLOOR_Z)
        return bool(rules.execute(pi, mu, tau, 1.0, 0.1))

    def zero_bin0(probs):
        arr = np.asarray(probs, dtype=float).copy()
        arr[0] = 0.0
        total = float(arr.sum())
        if total <= 0.0:
            return None
        return arr / total

    exec_rows = []
    for rec in row_records:
        orig = execute_decision(rec["probs_1"])
        zeroed = zero_bin0(rec["probs_1"])
        zeroed_exec = None if zeroed is None else execute_decision(zeroed)
        exec_rows.append({
            "proposal_id": rec["proposal_id"],
            "execute_original": orig,
            "execute_bin0_zeroed": zeroed_exec,
            "changed": None if zeroed_exec is None else bool(orig != zeroed_exec),
        })
    exec_orig = sum(1 for x in exec_rows if x["execute_original"])
    exec_zero = sum(1 for x in exec_rows if x["execute_bin0_zeroed"])
    exec_changed = sum(1 for x in exec_rows if x["changed"])
    changed_direction = {
        "skip_to_execute": sum(1 for x in exec_rows if x["execute_bin0_zeroed"] and not x["execute_original"]),
        "execute_to_skip": sum(1 for x in exec_rows if x["execute_original"] and x["execute_bin0_zeroed"] is False),
    }
    lat1 = [rec["latency_s_1"] for rec in row_records]
    comp1 = [rec["sidecar_compute_s_1"] for rec in row_records]
    repeatability = {
        "n_rows": len(row_records),
        "overall_max_abs_diff": max(all_diffs),
        "overall_mean_abs_diff": statistics.fmean(all_diffs),
        "per_row_max_abs_diff_max": max(per_row_max),
        "per_row_max_abs_diff_median": statistics.median(per_row_max),
        "bin0_max": max(bin0_first),
        "bin0_median": statistics.median(bin0_first),
        "bin0_max_second": max(bin0_second),
        "bin0_median_second": statistics.median(bin0_second),
        "bin0_positive_rows": sum(1 for x in bin0_first if x > 0),
        "execute_original": exec_orig,
        "execute_bin0_zeroed": exec_zero,
        "execute_changed": exec_changed,
        "execute_change_direction": changed_direction,
        "sidecar_latency_s": {
            "mean": statistics.fmean(lat1),
            "median": statistics.median(lat1),
            "min": min(lat1),
            "max": max(lat1),
        },
        "sidecar_compute_s": {
            "mean": statistics.fmean(comp1),
            "median": statistics.median(comp1),
            "min": min(comp1),
            "max": max(comp1),
        },
    }
    (OUT / "rows_repeatability.jsonl").write_text(
        "".join(json.dumps(r, sort_keys=True) + "\n" for r in row_records)
    )
    (OUT / "execute_change.json").write_text(json.dumps(exec_rows, indent=1, sort_keys=True) + "\n")
    (OUT / "repeatability.json").write_text(json.dumps({
        "bind": bind_info,
        "source": {
            "roster_dir": str(ROSTER),
            "manifest_sha256": manifest_sha,
            "dev_inputs_sha256": inputs_sha,
            "first64_sha256": first64_sha,
            "first64_rows": 64,
            "first64_instances": len({r["instance"] for r in rows}),
            "first64_nodes": sorted({r["node"] for r in rows}),
        },
        "summary": repeatability,
    }, indent=1, sort_keys=True) + "\n")
    print("REPEATABILITY " + json.dumps(repeatability, sort_keys=True), flush=True)

    # Item 2: start proposer on GPU0 while sidecar remains loaded on GPU1.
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
        "--host", "127.0.0.1", "--port", str(PROPOSER_PORT), "--threads", str(THREADS),
    ]
    (OUT / "proposer.argv.json").write_text(json.dumps(cmd, indent=1) + "\n")
    logf = (OUT / "llama-server.log").open("w")
    proc = None
    try:
        proc = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, env=env, cwd=str(OUT))
        PROC = proc
        (OUT / "server.pid").write_text(str(proc.pid) + "\n")
        ready = False
        deadline = time.time() + 600
        while time.time() < deadline:
            try:
                with opener.open(f"http://127.0.0.1:{PROPOSER_PORT}/health", timeout=3) as r:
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
        snap("both_loaded.txt")

        def tokenize_count(text):
            for payload in ({"content": text}, {"model": "gemma4_31b", "content": text}):
                req = urllib.request.Request(
                    f"http://127.0.0.1:{PROPOSER_PORT}/tokenize",
                    data=json.dumps(payload).encode(),
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with opener.open(req, timeout=120) as r:
                        obj = json.loads(r.read().decode())
                    toks = obj.get("tokens")
                    if isinstance(toks, list):
                        return len(toks)
                except urllib.error.HTTPError:
                    continue
                except Exception:
                    continue
            return None

        block = (
            "Synthetic campaign history line. Node synthetic_task. "
            "Budget trial synthetic of 20. Incumbent synthetic configuration. "
            "Recent edit synthetic outcome. Propose the next edit.\n"
        )
        probe = block * 200
        per_block = tokenize_count(probe)
        if per_block is not None and per_block > 0:
            toks_per_block = per_block / 200.0
            repeats = max(1, int(PROMPT_TARGET_TOKENS / toks_per_block))
            text = block * repeats
            n = tokenize_count(text)
            if n is not None:
                lo, hi = 0, len(text)
                while lo < hi:
                    mid = (lo + hi + 1) // 2
                    c = tokenize_count(text[:mid])
                    if c is not None and c <= PROMPT_TARGET_TOKENS:
                        lo = mid
                    else:
                        hi = mid - 1
                content = text[:lo]
                content_tokens = tokenize_count(content)
            else:
                content = text
                content_tokens = None
        else:
            # Fallback: tokenizer endpoint absent; use a conservative character estimate.
            content = block * int(PROMPT_TARGET_TOKENS / 16)
            content_tokens = None

        messages = [
            {"role": "system", "content": "You are an automated research proposer. Return one proposed edit only."},
            {"role": "user", "content": content + "\nReturn the next proposed edit."},
        ]
        trials = []
        for trial in range(4):
            body = {
                "model": "gemma4_31b", "messages": messages, "max_tokens": MAX_TOKENS,
                "temperature": 0, "seed": 0, "cache_prompt": False,
            }
            wall0 = time.perf_counter()
            req = urllib.request.Request(
                f"http://127.0.0.1:{PROPOSER_PORT}/v1/chat/completions",
                data=json.dumps(body).encode(),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with opener.open(req, timeout=900) as r:
                    resp = json.loads(r.read().decode())
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode(errors="replace")[:1000]
                trials.append({"trial": trial, "error": f"HTTP {exc.code}: {detail}"})
                break
            wall = time.perf_counter() - wall0
            usage = resp.get("usage", {})
            timings = resp.get("timings", {})
            trials.append({
                "trial": trial,
                "warmup": trial == 0,
                "wall_s": wall,
                "prompt_tokens": usage.get("prompt_tokens"),
                "completion_tokens": usage.get("completion_tokens"),
                "total_tokens": usage.get("total_tokens"),
                "finish_reason": (resp.get("choices") or [{}])[0].get("finish_reason"),
                "content_sha256": sha256_bytes(((resp.get("choices") or [{}])[0].get("message") or {}).get("content", "").encode()),
                "timings": timings,
            })
            print("TRIAL " + json.dumps(trials[-1], sort_keys=True), flush=True)
            if content_tokens is None:
                # verify prompt fits; if context error happens, break and fail clearly.
                pass

        measured = [t for t in trials if not t.get("warmup") and "error" not in t]
        if not measured:
            measured = [t for t in trials if "error" not in t]
        if not measured:
            raise RuntimeError(f"no proposer trial completed: {trials!r}")

        # Sidecar steady-state timing with both services up on one real-length row.
        lengths = [len(r["prompt"]["state"]) + len(r["prompt"]["proposal"]) for r in rows]
        med_len = statistics.median(lengths)
        sel_idx = min(range(len(rows)), key=lambda i: abs(lengths[i] - med_len))
        sel = rows[sel_idx]
        sel_row = {
            "node": sel["node"], "features": {},
            "prompt": {"state": sel["prompt"]["state"], "proposal": sel["prompt"]["proposal"]},
        }
        side_lat = []
        side_comp = []
        for _ in range(15):
            f = prior.forecast(sel_row)
            if f.fallback is not None:
                raise RuntimeError("unexpected sidecar fallback during throughput")
            side_lat.append(f.latency_s)
            side_comp.append(f.info.get("sidecar_compute_s"))

        def med_timing(key):
            vals = [t.get("timings", {}).get(key) for t in measured if isinstance(t.get("timings"), dict)]
            vals = [float(v) for v in vals if isinstance(v, (int, float)) and math.isfinite(v)]
            return statistics.median(vals) if vals else None

        def med_field(key):
            vals = [float(t[key]) for t in measured if isinstance(t.get(key), (int, float))]
            return statistics.median(vals) if vals else None

        proposer_wall = med_field("wall_s")
        proposer_prompt_tokens = med_field("prompt_tokens")
        proposer_completion_tokens = med_field("completion_tokens")
        proposer_prefill_tps = med_timing("prompt_per_second")
        proposer_decode_tps = med_timing("predicted_per_second")
        if proposer_prefill_tps is None and proposer_prompt_tokens and proposer_wall:
            proposer_prefill_tps = proposer_prompt_tokens / proposer_wall
        sidecar_median_s = statistics.median(side_lat)
        sidecar_median_compute_s = statistics.median([x for x in side_comp if isinstance(x, (int, float))])
        wall_per_proposal = proposer_wall + sidecar_median_s

        # GPU-hour projections (two cards: proposer on L40S0, sidecar on L40S1).
        worker_cpu_h_per_campaign = 5987.3 / 252.0 / 3600.0  # released D.3b worker_seconds
        central_calls_per_campaign = 26.15  # released D.3b A5 calls/campaign
        cap_calls_per_campaign = 80.0

        def projection(n_starts, arms, sidecar_arms, calls_per_campaign):
            campaigns = n_starts * arms
            calls = campaigns * calls_per_campaign
            proposer_gpu_h = calls * proposer_wall / 3600.0
            sidecar_gpu_h = n_starts * sidecar_arms * calls_per_campaign * sidecar_median_s / 3600.0
            worker_cpu_h = campaigns * worker_cpu_h_per_campaign
            return {
                "n_starts": n_starts,
                "arms": arms,
                "sidecar_arms": sidecar_arms,
                "campaigns": campaigns,
                "calls_per_campaign": calls_per_campaign,
                "manager_calls": calls,
                "worker_cpu_h": worker_cpu_h,
                "proposer_gpu_h": proposer_gpu_h,
                "sidecar_gpu_h": sidecar_gpu_h,
                "total_gpu_h": proposer_gpu_h + sidecar_gpu_h,
            }

        projections = {
            "assumptions": {
                "services": "proposer on L40S0, sidecar on L40S1, one service pair per independent lane",
                "proposer_threads": THREADS,
                "request_batching": "-np 1, cache_prompt=false; requests within a campaign sequential",
                "wall_per_proposal_s": wall_per_proposal,
                "proposer_wall_s": proposer_wall,
                "sidecar_forecast_s": sidecar_median_s,
                "sidecar_compute_s": sidecar_median_compute_s,
                "worker_cpu_h_per_campaign": worker_cpu_h_per_campaign,
                "central_calls_per_campaign": central_calls_per_campaign,
                "cap_calls_per_campaign": cap_calls_per_campaign,
                "parallelism": "GPU-hours sum card-time across lanes; parallel lanes do not change GPU-hours, only calendar wall time",
            },
            "pilot_56_starts_F_X": {
                "cap80_sidecar_F_only": projection(56, 2, 1, cap_calls_per_campaign),
                "cap80_sidecar_both_shadow": projection(56, 2, 2, cap_calls_per_campaign),
                "central_sidecar_F_only": projection(56, 2, 1, central_calls_per_campaign),
                "central_sidecar_both_shadow": projection(56, 2, 2, central_calls_per_campaign),
            },
            "confirmation_two_arms_per_start": {
                "cap80_sidecar_F_only": {n: projection(n, 2, 1, cap_calls_per_campaign) for n in (126, 252, 427)},
                "cap80_sidecar_both_shadow": {n: projection(n, 2, 2, cap_calls_per_campaign) for n in (126, 252, 427)},
                "central_sidecar_F_only": {n: projection(n, 2, 1, central_calls_per_campaign) for n in (126, 252, 427)},
                "central_sidecar_both_shadow": {n: projection(n, 2, 2, central_calls_per_campaign) for n in (126, 252, 427)},
            },
        }

        throughput = {
            "synthetic_prompt": {
                "content_tokens": content_tokens,
                "target_content_tokens": PROMPT_TARGET_TOKENS,
                "max_tokens": MAX_TOKENS,
            },
            "trials": trials,
            "measured_trials": len(measured),
            "proposer": {
                "wall_s_median": proposer_wall,
                "prompt_tokens_median": proposer_prompt_tokens,
                "completion_tokens_median": proposer_completion_tokens,
                "prefill_tokens_per_second": proposer_prefill_tps,
                "decode_tokens_per_second": proposer_decode_tps,
            },
            "sidecar_real_length": {
                "selected_row_index": sel_idx,
                "selected_proposal_id": sel["proposal_id"],
                "selected_chars": lengths[sel_idx],
                "n": len(side_lat),
                "latency_s_mean": statistics.fmean(side_lat),
                "latency_s_median": statistics.median(side_lat),
                "latency_s_min": min(side_lat),
                "latency_s_max": max(side_lat),
                "compute_s_median": sidecar_median_compute_s,
            },
            "wall_seconds_per_proposal": wall_per_proposal,
            "projections": projections,
        }
        (OUT / "throughput.json").write_text(json.dumps(throughput, indent=1, sort_keys=True) + "\n")
        print("THROUGHPUT " + json.dumps(throughput, sort_keys=True), flush=True)
    finally:
        # Stop both services and verify.
        try:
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
            logf.close()
        except Exception:
            pass
        time.sleep(2)
        snap("after_stop.txt")
    return 0


if __name__ == "__main__":
    try:
        rc = main()
        (OUT / "STATUS").write_text(f"DONE rc={rc} utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n")
        raise SystemExit(rc)
    except BaseException as exc:
        try:
            if SIDECAR is not None:
                SIDECAR.stop()
        except Exception:
            pass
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
        (OUT / "STATUS").write_text(
            f"FAILED {type(exc).__name__}: {exc} utc={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n"
        )
        traceback.print_exc()
        raise
