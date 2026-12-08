#!/usr/bin/env bash
# D.3b same-job smoke REHEARSAL, attempt c (compute/20261208-01).
# Corrects the attempt-a/b isolation defect found by the coordinator: the
# proposer is started with CUDA_VISIBLE_DEVICES=<leased UUID> and the script
# fails closed unless nvidia-smi shows the server PID on that card only and
# no foreign PID on it.  Adds the real proposer completion (attempt b) and
# records the six staged tokenizer snapshots.  No campaign, no real A5 forward.
set -uo pipefail

BASE=/data1/zli538/paperb_d3b_smoke_20261208
A=$BASE/dryrun-20261208a
RUN=$BASE/dryrun-20261208c
GPU_INDEX=7
GPU_UUID=GPU-3719bd35-06de-4674-7c7a-e56136fed589
LOCK=/data1/zli538/r1_locks/gpu7.lock
SERVER_PORT=18087
SIDECAR_PORT=18088
P4=/data1/zli538/paperb_p4_20261127/venv/bin/python
CAMPAIGN=/data1/zli538/paperb_d3a_20261129/venv/bin/python
AUDIT_SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
HARNESS=/data1/zli538/paperb_d3a_20261129/repo/harness
LLAMA=/data1/zli538/paperb_d3a_20261129/opt/llama.cpp/build/bin/llama-server
GGUF=/data1/zli538/paperb_d3a_20261129/models/google_gemma-4-31B-it-Q4_K_M.gguf
TOK_CACHE=/data1/zli538/paperb_p4_20261129/runs/p4-fix2-labelfree-20261129-g/hf/hub

mkdir -p "$RUN/logs"
exec > >(tee -a "$RUN/logs/dryrun.log") 2>&1
echo "DRYRUNC_START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) user=$(id -un)"
[[ -f "$A/repo/r1/c3/serve.py" ]] || { echo "DRYRUNC_FAIL: attempt-a repo missing"; exit 1; }
[[ -f "$A/fake/A5_pin.json" ]] || { echo "DRYRUNC_FAIL: attempt-a fake pin missing"; exit 1; }
EXPECTED_DIGEST=$(cat "$A/fake/expected-digest.txt")

SERVER_PID=""; SIDECAR_PID=""; SAMPLER_PID=""; LOCKED=0
cleanup() {
  [[ -n "$SIDECAR_PID" ]] && kill "$SIDECAR_PID" 2>/dev/null || true
  [[ -n "$SERVER_PID" ]] && kill "$SERVER_PID" 2>/dev/null || true
  sleep 2
  [[ -n "$SIDECAR_PID" ]] && kill -9 "$SIDECAR_PID" 2>/dev/null || true
  [[ -n "$SERVER_PID" ]] && kill -9 "$SERVER_PID" 2>/dev/null || true
  [[ -n "$SAMPLER_PID" ]] && kill "$SAMPLER_PID" 2>/dev/null || true
  touch "$RUN/sampling.stop"
  [[ "$LOCKED" == 1 ]] && exec 9>&-
}
trap cleanup EXIT
fail() { echo "DRYRUNC_FAIL: $*"; echo "DRYRUNC_EXIT=1"; exit 1; }

isolation_check() {
  local tag=$1
  local f="$RUN/gpu-isolation-$tag.csv"
  nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$f"
  local bad oncard foreign envpin
  bad=$(awk -F', ' -v p="$SERVER_PID" -v u="$GPU_UUID" '$2==p && $1!=u {print}' "$f")
  [[ -z "$bad" ]] || fail "isolation $tag: server PID $SERVER_PID on a non-leased card: $bad"
  oncard=$(awk -F', ' -v p="$SERVER_PID" -v u="$GPU_UUID" '$2==p && $1==u' "$f" | wc -l | tr -d ' ')
  [[ "$oncard" -ge 1 ]] || fail "isolation $tag: server PID $SERVER_PID not visible on leased card $GPU_UUID"
  foreign=$(awk -F', ' -v p="$SERVER_PID" -v u="$GPU_UUID" '$1==u && $2!=p {print}' "$f")
  [[ -z "$foreign" ]] || fail "isolation $tag: foreign process on leased card: $foreign"
  envpin=$(tr '\0' '\n' < "/proc/$SERVER_PID/environ" | awk -F= '$1=="CUDA_VISIBLE_DEVICES"{print $2}')
  [[ "$envpin" == "$GPU_UUID" ]] || fail "isolation $tag: server env pin '$envpin' != '$GPU_UUID'"
  echo "ISOLATION_OK $tag server_pid=$SERVER_PID on_leased=$oncard env=$envpin rows=$(wc -l < "$f")" | tee -a "$RUN/isolation.txt"
}

exec 9>"$LOCK"
flock -n 9 || { echo "DRYRUNC_FAIL: gpu7 lease busy"; echo "DRYRUNC_EXIT=3"; exit 3; }
LOCKED=1
cat > "$RUN/lease.json" <<EOF
{"schema":"d3b_dryrun_lease/v1","host":"$(hostname)","card_index":$GPU_INDEX,
 "gpu_uuid":"$GPU_UUID","lock_path":"$LOCK","holder_pid":$$,
 "acquired_utc":"$(date -u +%Y-%m-%dT%H:%M:%SZ)"}
EOF
echo "LEASE_OK holder=$$"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu,driver_version \
  --format=csv,noheader -i "$GPU_INDEX" | tee "$RUN/card-before.txt"
USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits -i "$GPU_INDEX")
[[ "$USED" -le 200 ]] || fail "card $GPU_INDEX busy (${USED} MiB)"
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader \
  > "$RUN/co-tenants-before.txt"
grep -q "$GPU_UUID" "$RUN/co-tenants-before.txt" && fail "another process already on $GPU_UUID"

rm -f "$RUN/sampling.stop"
(
  while [[ ! -f "$RUN/sampling.stop" ]]; do
    nvidia-smi --query-gpu=timestamp,memory.used,memory.total,utilization.gpu \
      --format=csv,noheader,nounits -i "$GPU_INDEX" >> "$RUN/vram-gpu.csv"
    sleep 1
  done
) &
SAMPLER_PID=$!

export CUDA_VISIBLE_DEVICES="$GPU_UUID"
echo "CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES"
echo "SERVER_START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
"$LLAMA" -m "$GGUF" --host 127.0.0.1 --port "$SERVER_PORT" -ngl 999 -c 32768 -np 1 \
  --jinja --chat-template-kwargs '{"enable_thinking":false}' \
  --cache-type-k q8_0 --cache-type-v q8_0 --no-webui \
  > "$RUN/logs/llama-server.log" 2>&1 &
SERVER_PID=$!
echo "SERVER_PID=$SERVER_PID"
for i in $(seq 1 240); do
  python3 - "$SERVER_PORT" >/dev/null 2>&1 <<'PY' && break
import sys, urllib.request
urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=2).read()
PY
  kill -0 "$SERVER_PID" 2>/dev/null || fail "server exited before health"
  sleep 1
done
echo "SERVER_HEALTH_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"
nvidia-smi --query-gpu=index,memory.used --format=csv,noheader -i "$GPU_INDEX" | tee "$RUN/after-load.txt"
isolation_check after-load

echo "SIDECAR_START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
(
  cd "$A/repo" || exit 1
  PYTHONPATH="$A/repo" "$P4" -m r1.c3.serve --pin "$A/fake/A5_pin.json" \
    --port "$SIDECAR_PORT" --fake "$A/fake/fixed.json" --ready-file "$RUN/sidecar.ready" \
    > "$RUN/logs/sidecar.log" 2>&1
) &
SIDECAR_PID=$!
for i in $(seq 1 120); do
  python3 - "$SIDECAR_PORT" >/dev/null 2>&1 <<'PY' && break
import sys, urllib.request
urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=2).read()
PY
  kill -0 "$SIDECAR_PID" 2>/dev/null || fail "sidecar exited before health"
  sleep 1
done
python3 - "$SIDECAR_PORT" "$EXPECTED_DIGEST" "$RUN/sidecar-health.json" <<'PY'
import json, sys, urllib.request
body = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=5).read())
assert body.get("status") == "ok" and body.get("digest") == sys.argv[2], body
open(sys.argv[3], "w").write(json.dumps(body, indent=1, sort_keys=True) + "\n")
print(json.dumps(body, sort_keys=True))
PY
echo "SIDECAR_HEALTH_OK $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# ---- proposer completion ---------------------------------------------------
echo "COMPLETION_START $(date -u +%Y-%m-%dT%H:%M:%SZ)"
python3 - "$SERVER_PORT" "$RUN/completion.json" <<'PY'
import json, sys, time, urllib.request
port = sys.argv[1]
base = f"http://127.0.0.1:{port}"
models = json.loads(urllib.request.urlopen(base + "/v1/models", timeout=10).read())
mid = models["data"][0]["id"]
body = json.dumps({"model": mid,
                   "messages": [{"role": "user", "content": "Reply with the single word: ok"}],
                   "max_tokens": 8, "temperature": 0, "stream": False}).encode()
req = urllib.request.Request(base + "/v1/chat/completions", data=body,
                             headers={"Content-Type": "application/json"})
t0 = time.perf_counter()
resp = json.loads(urllib.request.urlopen(req, timeout=300).read())
wall = time.perf_counter() - t0
out = {"model": mid, "wall_s": wall,
       "usage": resp.get("usage"),
       "content": resp["choices"][0]["message"].get("content"),
       "finish_reason": resp["choices"][0].get("finish_reason")}
open(sys.argv[2], "w").write(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps(out, sort_keys=True))
PY
rc=$?; cat "$RUN/completion.json" 2>/dev/null
[[ $rc -eq 0 ]] || fail "proposer completion failed (rc=$rc)"
echo "COMPLETION_DONE $(date -u +%Y-%m-%dT%H:%M:%SZ)"
sleep 2
nvidia-smi --query-gpu=index,memory.used,utilization.gpu --format=csv,noheader -i "$GPU_INDEX" | tee "$RUN/after-completion.txt"
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader \
  | tee "$RUN/compute-apps-after-completion.txt"
isolation_check after-completion

# ---- last health from the campaign environment ----------------------------
echo "== last health (campaign venv) =="
(
  cd "$A/repo" || exit 1
  PYTHONPATH="$A/repo:$AUDIT_SHIM" "$CAMPAIGN" - "$SIDECAR_PORT" "$EXPECTED_DIGEST" <<'PY'
import json, sys, urllib.request
body = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{sys.argv[1]}/health", timeout=5).read())
assert body["status"] == "ok" and body["digest"] == sys.argv[2], body
print("LAST_HEALTH_OK", json.dumps(body, sort_keys=True))
PY
)

# ---- staged tokenizer snapshots (revision + file count, symlinks followed) --
echo "== staged tokenizer snapshots ==" | tee "$RUN/tokenizer-snapshots.txt"
for name in Qwen/Qwen3.5-0.8B-Base Qwen/Qwen3.5-4B-Base convaiinnovations/laya-typed-decisions \
            startlux-models/StartLux-Decision-v1.1-0.8B-Instant \
            startlux-models/StartLux-Decision-v1.1-2B-Instant \
            startlux-models/StartLux-Decision-v1.1-4B-Instant; do
  d="$TOK_CACHE/models--${name//\//--}"
  if [[ -d "$d" ]]; then
    revs=$(ls "$d/snapshots" 2>/dev/null | tr '\n' ',' )
    files=$(find -L "$d/snapshots" -type f 2>/dev/null | wc -l)
    echo "$name snapshots=$revs files=$files" | tee -a "$RUN/tokenizer-snapshots.txt"
  else
    echo "$name MISSING" | tee -a "$RUN/tokenizer-snapshots.txt"
  fi
done

# ---- environment extras ----------------------------------------------------
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$A/repo:$AUDIT_SHIM" "$CAMPAIGN" - \
  > "$RUN/env-extra.txt" 2>&1 <<'PY'
import importlib, json
out = {}
for m in ("langchain_openai", "openai", "httpx"):
    try:
        x = importlib.import_module(m); out[m] = getattr(x, "__version__", "?")
    except Exception as e:  # noqa: BLE001
        out[m] = f"FAIL {e!r}"
print(json.dumps(out, indent=1, sort_keys=True))
PY
cat "$RUN/env-extra.txt"

# ---- teardown --------------------------------------------------------------
kill "$SIDECAR_PID" 2>/dev/null || true
kill "$SERVER_PID" 2>/dev/null || true
for i in $(seq 1 60); do kill -0 "$SERVER_PID" 2>/dev/null || break; sleep 1; done
kill -9 "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
wait "$SIDECAR_PID" 2>/dev/null || true
touch "$RUN/sampling.stop"; sleep 2
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,utilization.gpu \
  --format=csv,noheader -i "$GPU_INDEX" | tee "$RUN/card-after.txt"
PEAK=$(awk -F, 'BEGIN{m=0} {gsub(/ /,"",$2); if ($2+0>m) m=$2+0} END{print m+0}' "$RUN/vram-gpu.csv")
echo "PEAK_VRAM_MIB=$PEAK" | tee "$RUN/timings.txt"
grep -E 'DRYRUNC_START|SERVER_START|SERVER_HEALTH_OK|SIDECAR_START|SIDECAR_HEALTH_OK|COMPLETION_START|COMPLETION_DONE' "$RUN/logs/dryrun.log" | tee -a "$RUN/timings.txt"
cat > "$RUN/receipt.json" <<EOF
{"schema":"d3b_smoke_rehearsal/v1","label":"ENGINEERING_ONLY","task":"compute/20261208-01",
 "host":"$(hostname)","card_index":$GPU_INDEX,"gpu_uuid":"$GPU_UUID","lease":"$RUN/lease.json",
 "server_pin":"1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609",
 "gguf_pin":"2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
 "sidecar_pin":"fake","sidecar_digest":"$EXPECTED_DIGEST","peak_vram_mib":$PEAK,
 "completion":true,"cuda_visible_devices":"$GPU_UUID","isolation":"after-load+after-completion","result":"REHEARSAL_DONE"}
EOF
echo "RECEIPT $RUN/receipt.json"
echo "DRYRUNC_EXIT=0"
echo "DRYRUNC_END $(date -u +%Y-%m-%dT%H:%M:%SZ)"
