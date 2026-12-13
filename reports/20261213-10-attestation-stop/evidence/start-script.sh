#!/usr/bin/env bash
# compute/20261213-10 step 2 — TASL-7 proposer start for the D.3c attestation.
# Engineering staging only: proposer lease + pinned llama-server; NO worker lease,
# NO sidecar, NO campaign, NO protected read.  The server is left running.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_proposer_20261213a
LEASE=/home/dowling/r1_locks/gpu0.lock
BIN=/home/dowling/exam-x/work/llama.cpp/build-exam/bin/llama-server
MODEL=/home/dowling/exam-x/models/gemma4_31b/google_gemma-4-31B-it-Q4_K_M.gguf
GPU_UUID=GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1
BASE_URL=http://100.106.74.50:8095/v1
PORT=8095
OUT=$ROOT/proposer

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "attempt root already exists: $ROOT"
mkdir -p "$OUT"
exec > >(tee -a "$OUT/driver.log") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-proposer-attest-20261213a task=compute/20261213-10 host=TASL-7"

# --- pinned inputs and host ---
test -x "$BIN" || fail "llama-server absent"
test -f "$MODEL" || fail "model absent"
test "$(sha256sum "$BIN" | awk '{print $1}')" = "b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b" || fail "server build hash mismatch"
test "$(stat -c %s "$MODEL")" = "19598489952" || fail "model size mismatch"
echo "host $(hostname) time $(date -u +%FT%TZ)"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total,driver_version --format=csv,noheader | tee "$OUT/gpu-before.csv"

# --- card must be empty under R1-CARD-SHARE admission (max_foreign_processes=0) ---
apps=$(nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader || true)
test -z "$apps" || { echo "$apps" > "$OUT/foreign-apps.txt"; fail "foreign compute process at admission: $apps"; }
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | tr -d ' ')
test "$used" -le 200 || fail "GPU memory used ${used} MiB > 200 at admission"

# --- proposer lease (non-blocking) + held-time record ---
exec 9>"$LEASE"
flock -n 9 || fail "proposer lease busy: $LEASE"
note "gpu0.lock held (fd 9)"
python3 - "$OUT/gpu-lease.json" "$$" "$LEASE" "$GPU_UUID" <<'PY'
import datetime as dt, json, sys
path, pid, lease, uuid = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
json.dump({"schema": "d3c_gpu_lease/v1", "host": "TASL-7", "gpu_uuid": uuid,
           "lease_path": lease, "pid": pid, "proposer_pid": None,
           "started_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "ended_utc": None, "held_seconds": None},
          open(path, "w"), sort_keys=True)
PY

# --- start the pinned proposer (G.4 exam settings; bind 0.0.0.0 so TASL-2 can reach it) ---
setsid "$BIN" -m "$MODEL" --alias gemma4_31b \
  -c 32768 -ngl 999 -np 1 --jinja \
  --chat-template-kwargs '{"enable_thinking":false}' \
  --cache-type-k q8_0 --cache-type-v q8_0 --no-webui \
  --host 0.0.0.0 --port "$PORT" \
  > "$OUT/llama-server.log" 2>&1 &
SERVER=$!
echo "$SERVER" > "$OUT/server.pid"
echo "$(date -u +%FT%TZ) server_pid=$SERVER" >> "$OUT/server.pid"
python3 - "$OUT/gpu-lease.json" "$SERVER" <<'PY'
import json, sys
path, pid = sys.argv[1], int(sys.argv[2]); r = json.load(open(path))
r["proposer_pid"] = pid
json.dump(r, open(path, "w"), sort_keys=True)
PY
note "llama-server started pid $SERVER"

# --- wait for /health ---
for i in $(seq 1 300); do
  if curl -fsS --max-time 3 "http://127.0.0.1:${PORT}/health" > "$OUT/health.json" 2>"$OUT/health.err"; then
    note "health ready after ${i}s"
    break
  fi
  kill -0 "$SERVER" 2>/dev/null || { tail -40 "$OUT/llama-server.log"; fail "server exited before health"; }
  sleep 1
done
curl -fsS --max-time 5 "http://127.0.0.1:${PORT}/health" > "$OUT/health.json"
curl -fsS --max-time 5 "http://127.0.0.1:${PORT}/props" > "$OUT/props.json"
curl -fsS --max-time 5 "http://127.0.0.1:${PORT}/v1/models" > "$OUT/models.json"

# --- capture the live identity and write the attestation ---
PID=$(cat "$OUT/server.pid" | awk '{print $1}')
fd9=$(readlink "/proc/$PID/fd/9" 2>/dev/null || true)
test "$fd9" = "$LEASE" || fail "server does not hold the lease fd 9 (got: ${fd9:-none})"
gpu_model=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
MODEL_SHA=$(sha256sum "$MODEL" | awk '{print $1}')
BIN_SHA=$(sha256sum "$BIN" | awk '{print $1}')
python3 - "$OUT/proposer-attestation.json" "$GPU_UUID" "$gpu_model" "$BASE_URL" "$LEASE" "$PID" "$MODEL_SHA" "$BIN_SHA" <<'PY'
import datetime as dt, json, sys
path, uuid, model, base, lease, pid, msha, bsha = sys.argv[1:]
json.dump({"schema": "d3c_proposer_attestation/v1", "host": "TASL-7",
           "gpu_uuid": uuid, "gpu_model": model, "base_url": base,
           "lease_path": lease, "lease_held": True, "pid": int(pid),
           "model_file_sha256": msha, "server_build_sha256": bsha,
           "observed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
          open(path, "w"), sort_keys=True, indent=1)
PY

# --- proposer identity (bound by the runtime) ---
python3 - "$OUT/proposer-identity.json" "$BASE_URL" "$MODEL_SHA" "$BIN_SHA" <<'PY'
import json, sys
path, base, msha, bsha = sys.argv[1:]
json.dump({"model": "gemma4_31b", "base_url": base,
           "model_file_sha256": msha, "server_build_sha256": bsha,
           "context_tokens": 32768, "thinking": False,
           "schema": "manager_proposal/v2-diff", "cache_prompt": False},
          open(path, "w"), sort_keys=True, indent=1)
PY

nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader > "$OUT/gpu-after.csv"
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$OUT/gpu-apps.csv"
{
  echo "task compute/20261213-10 step 2 (TASL-7 proposer attestation)"
  echo "remote_name d3c-proposer-attest-20261213a"
  echo "host $(hostname)"
  echo "lease $LEASE"
  echo "gpu_uuid $GPU_UUID"
  echo "server_pid $PID"
  echo "base_url $BASE_URL"
  echo "model_sha256 $MODEL_SHA"
  echo "server_build_sha256 $BIN_SHA"
  echo "observed_utc $(python3 -c 'import json;print(json.load(open("'"$OUT"'/proposer-attestation.json"))["observed_utc"])')"
  echo "health_utc $(date -u +%FT%TZ)"
} > "$OUT/run-record.txt"
echo "D3C_PROPOSER_READY $(date -u +%FT%TZ)" > "$OUT/DONE"

# --- keep the proposer up until the coordinator's launch (never restart) ---
RC=0
wait "$SERVER" || RC=$?
python3 - "$OUT/gpu-lease.json" <<'PY'
import datetime as dt, json, sys
path = sys.argv[1]; r = json.load(open(path))
end = dt.datetime.now(dt.timezone.utc)
start = dt.datetime.strptime(r["started_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
r["ended_utc"] = end.strftime("%Y-%m-%dT%H:%M:%SZ")
r["held_seconds"] = (end - start).total_seconds()
json.dump(r, open(path, "w"), sort_keys=True)
PY
echo "[$(date -u +%FT%TZ)] server exited rc=$RC"
exit "$RC"
