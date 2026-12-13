#!/usr/bin/env bash
# compute/20261213-10 step 2 finalize — attestation for the already-running pinned
# proposer.  No restart, no worker lease, no sidecar, no campaign.
set -euo pipefail
ROOT=/home/dowling/r1_tracks/d3c_proposer_20261213a
OUT=$ROOT/proposer
LEASE=/home/dowling/r1_locks/gpu0.lock
BIN=/home/dowling/exam-x/work/llama.cpp/build-exam/bin/llama-server
MODEL=/home/dowling/exam-x/models/gemma4_31b/google_gemma-4-31B-it-Q4_K_M.gguf
GPU_UUID=GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1
BASE_URL=http://100.106.74.50:8095/v1
fail() { echo "STOP: $*" >&2; exit 2; }

PID=$(cat "$OUT/server.pid" | awk 'NR==1{print $1}')
test -d "/proc/$PID" || fail "server pid $PID not live"
test "$(readlink /proc/$PID/fd/9)" = "$LEASE" || fail "server does not hold $LEASE on fd 9"
curl -fsS "http://127.0.0.1:8095/health" > "$OUT/health.json"
curl -fsS "http://127.0.0.1:8095/v1/models" > "$OUT/models.json"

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
python3 - "$OUT/proposer-identity.json" "$BASE_URL" "$MODEL_SHA" "$BIN_SHA" <<'PY'
import json, sys
path, base, msha, bsha = sys.argv[1:]
json.dump({"model": "gemma4_31b", "base_url": base,
           "model_file_sha256": msha, "server_build_sha256": bsha,
           "context_tokens": 32768, "thinking": False,
           "schema": "manager_proposal/v2-diff", "cache_prompt": False},
          open(path, "w"), sort_keys=True, indent=1)
PY

# The server itself now owns the flock: record it as the holder and keep a monitor
# that writes ended_utc/held_seconds when it exits (no restart).
python3 - "$OUT/gpu-lease.json" "$PID" <<'PY'
import json, sys
path, pid = sys.argv[1], int(sys.argv[2]); r = json.load(open(path))
r["pid"] = pid; r["proposer_pid"] = pid
json.dump(r, open(path, "w"), sort_keys=True)
PY
cat > "$OUT/finalize-lease.py" <<'PY'
import datetime as dt, json, sys, time
path, pid = sys.argv[1], int(sys.argv[2])
while True:
    try:
        open(f"/proc/{pid}/status").read()
    except OSError:
        break
    time.sleep(5)
r = json.load(open(path))
end = dt.datetime.now(dt.timezone.utc)
start = dt.datetime.strptime(r["started_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
r["ended_utc"] = end.strftime("%Y-%m-%dT%H:%M:%SZ")
r["held_seconds"] = (end - start).total_seconds()
json.dump(r, open(path, "w"), sort_keys=True)
PY
nohup setsid python3 "$OUT/finalize-lease.py" "$OUT/gpu-lease.json" "$PID" >/dev/null 2>&1 &
echo "$!" > "$OUT/lease-monitor.pid"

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
  echo "health $(cat "$OUT/health.json")"
  echo "observed_utc $(python3 -c 'import json;print(json.load(open("'"$OUT"'/proposer-attestation.json"))["observed_utc"])')"
} > "$OUT/run-record.txt"
echo "D3C_PROPOSER_READY $(date -u +%FT%TZ)" > "$OUT/DONE"
echo "--- attestation ---"; cat "$OUT/proposer-attestation.json"; echo
echo "--- identity ---"; cat "$OUT/proposer-identity.json"; echo
echo "--- health ---"; cat "$OUT/health.json"; echo
echo "FINALIZE_DONE"
