#!/usr/bin/env bash
# compute/20261213-10 G8-1 - fresh TASL-7 proposer + health adapter + release watchdog attestation.
# Engineering staging only: proposer lease + pinned llama-server + adapter + watchdog; NO worker
# lease, NO sidecar, NO campaign, NO protected read. The server/adapter/watchdog stay up until launch.
# Stable remote name: d3c-proposer-watchdog-20261215a. One invocation, no retry.
set -euo pipefail

ROOT=/home/dowling/r1_tracks/d3c_proposer_20261215a
OUT=$ROOT/proposer
RUNTIME=$ROOT/runtime
LEASE=/home/dowling/r1_locks/gpu0.lock
BIN=/home/dowling/exam-x/work/llama.cpp/build-exam/bin/llama-server
MODEL=/home/dowling/exam-x/models/gemma4_31b/google_gemma-4-31B-it-Q4_K_M.gguf
GPU_UUID=GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1
BASE_URL=http://100.106.74.50:8096/v1
BIND=100.106.74.51
PORT=8095
APORT=8096
WPORT=8097
ADAPTER_SRC=/home/dowling/r1_tracks/d3c_proposer_20261213b.adapter/d3c_health_adapter.py
ADAPTER=$RUNTIME/d3c_health_adapter.py
ADAPTER_SHA=02e745223e5cc35eb64a10c9d1e103740ceb32637a55a7d8a6a61be4cce51c8d
WATCHDOG_SRC=/home/dowling/r1_tracks/d3c_launch08_watchdog_source_20261215a.py
WATCHDOG=$RUNTIME/d3c_proposer_release_watchdog.py
WATCHDOG_SHA=747f7cc8cbf7b488233fefc71f95d654445cd09ba03580e616eb8d6fcea38209
SERVER_SHA=b70f488248ba6c77c1a0750ba666e08d827fc42cfdac918726b6704aaca47d8b
MODEL_SHA=2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75
MODEL_BYTES=19598489952

fail() { echo "STOP: $*" >&2; exit 2; }
note() { echo "[$(date -u +%FT%TZ)] PASS: $*"; }

test ! -e "$ROOT" || fail "attempt root already exists: $ROOT"
mkdir -p "$OUT" "$RUNTIME"
install -m 0644 "$ADAPTER_SRC" "$ADAPTER"
install -m 0600 "$WATCHDOG_SRC" "$WATCHDOG"
exec > >(tee -a "$OUT/driver.log") 2>&1
echo "remote-name=d3c-proposer-watchdog-20261215a task=compute/20261213-10-G8-1 host=TASL-7"
echo "[$(date -u +%FT%TZ)] start"

# --- pinned inputs and host ---
test -x "$BIN" || fail "llama-server absent"
test -f "$MODEL" || fail "model absent"
test -f "$ADAPTER" || fail "health adapter absent"
test -f "$WATCHDOG" || fail "watchdog absent"
test "$(sha256sum "$BIN" | awk '{print $1}')" = "$SERVER_SHA" || fail "server build hash mismatch"
test "$(sha256sum "$MODEL" | awk '{print $1}')" = "$MODEL_SHA" || fail "model hash mismatch"
test "$(stat -c %s "$MODEL")" = "$MODEL_BYTES" || fail "model size mismatch"
test "$(sha256sum "$ADAPTER" | awk '{print $1}')" = "$ADAPTER_SHA" || fail "adapter hash mismatch"
test "$(sha256sum "$WATCHDOG" | awk '{print $1}')" = "$WATCHDOG_SHA" || fail "watchdog hash mismatch"
echo "host $(hostname) time $(date -u +%FT%TZ)"
nvidia-smi --query-gpu=index,uuid,name,memory.used,memory.total,driver_version --format=csv,noheader | tee "$OUT/gpu-before.csv"
test "$(nvidia-smi --query-gpu=uuid --format=csv,noheader | head -1)" = "$GPU_UUID" || fail "GPU UUID differs"

# --- card must be empty under R1-CARD-SHARE admission (max_foreign_processes=0) ---
apps=$(nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader || true)
test -z "$apps" || { echo "$apps" > "$OUT/foreign-apps.txt"; fail "foreign compute process at admission: $apps"; }
used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | tr -d ' ')
test "$used" -le 200 || fail "GPU memory used ${used} MiB > 200 at admission"
ss -ltn 2>/dev/null | grep -qE ":${PORT}\b|:${APORT}\b|:${WPORT}\b" && fail "port ${PORT}/${APORT}/${WPORT} already listening"

# --- proposer lease (non-blocking) ---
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

# --- release token files (value never printed and never in any bound file) ---
umask 077
python3 - "$OUT/release-token.txt" <<'PY'
import secrets, sys
open(sys.argv[1], "w", encoding="utf-8").write(secrets.token_hex(32) + "\n")
PY
chmod 600 "$OUT/release-token.txt"
python3 - "$OUT/release-token.txt" "$ROOT/token-presence.json" <<'PY'
import json, os, stat, sys
path, out = sys.argv[1], sys.argv[2]
st = os.stat(path)
rec = {"path": path, "present": True, "mode": oct(stat.S_IMODE(st.st_mode)),
       "bytes": st.st_size, "token_value_written_here": False}
json.dump(rec, open(out, "w"), indent=1, sort_keys=True)
open(out, "a").write("\n")
print("TOKEN_FILE_READY", json.dumps(rec, sort_keys=True))
PY
umask 022

# --- start the pinned proposer (G.4 exam settings) ---
setsid "$BIN" -m "$MODEL" --alias gemma4_31b \
  -c 32768 -ngl 999 -np 1 --jinja \
  --chat-template-kwargs '{"enable_thinking":false}' \
  --cache-type-k q8_0 --cache-type-v q8_0 --no-webui \
  --host 0.0.0.0 --port "$PORT" \
  > "$OUT/llama-server.log" 2>&1 &
SERVER=$!
echo "$SERVER" > "$OUT/server.pid"
python3 - "$OUT/gpu-lease.json" "$SERVER" <<'PY'
import json, sys
path, pid = sys.argv[1], int(sys.argv[2]); r = json.load(open(path))
r["proposer_pid"] = pid
json.dump(r, open(path, "w"), sort_keys=True)
PY
note "llama-server started pid $SERVER"

# --- wait for direct /health ---
ready=0
for i in $(seq 1 600); do
  if curl -fsS --max-time 3 "http://127.0.0.1:${PORT}/health" > "$OUT/health.json" 2>"$OUT/health.err"; then
    ready=1; note "direct health ready after ${i}s"; break
  fi
  kill -0 "$SERVER" 2>/dev/null || { tail -40 "$OUT/llama-server.log"; fail "server exited before health"; }
  sleep 1
done
test "$ready" = 1 || fail "server health timeout"
curl -fsS --max-time 5 "http://127.0.0.1:${PORT}/props" > "$OUT/props.json"
curl -fsS --max-time 5 "http://127.0.0.1:${PORT}/v1/models" > "$OUT/models.json"

# --- start the reviewed loopback health adapter ---
setsid python3 "$ADAPTER" --bind "$BIND" --port "$APORT" --pid "$SERVER" --lease "$LEASE" \
  > "$OUT/health-adapter.log" 2>&1 &
ADAPTER_PID=$!
echo "$ADAPTER_PID" > "$OUT/adapter.pid"
note "health adapter started pid $ADAPTER_PID"
aready=0
for i in $(seq 1 120); do
  if curl -fsS --max-time 5 "http://${BIND}:${APORT}/health" > "$OUT/adapter-health.json" 2>"$OUT/adapter-health.err"; then
    aready=1; note "adapter health ready after ${i}s"; break
  fi
  kill -0 "$ADAPTER_PID" 2>/dev/null || { tail -40 "$OUT/health-adapter.log"; fail "adapter exited before health"; }
  sleep 1
done
test "$aready" = 1 || fail "adapter health timeout"
python3 - "$OUT/adapter-health.json" "$SERVER" "$GPU_UUID" "$LEASE" <<'PY'
import json, sys
path, pid, uuid, lease = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
h = json.load(open(path))
assert h.get("status") == "ok", h
assert h.get("pid") == pid, h
assert h.get("gpu_uuid") == uuid, h
assert h.get("lease_path") == lease, h
print("ADAPTER_HEALTH_OK", json.dumps(h, sort_keys=True))
PY
curl -fsS --max-time 5 "http://${BIND}:${APORT}/v1/models" > "$OUT/adapter-models.json"

# --- live identity checks against the actual server process ---
fd9=$(readlink "/proc/$SERVER/fd/9" 2>/dev/null || true)
test "$fd9" = "$LEASE" || fail "server does not hold the lease fd 9 (got: ${fd9:-none})"
gpu_model=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -1)
MODEL_SHA_NOW=$(sha256sum "$MODEL" | awk '{print $1}')
BIN_SHA_NOW=$(sha256sum "$BIN" | awk '{print $1}')

python3 - "$OUT/proposer-attestation.json" "$GPU_UUID" "$gpu_model" "$BASE_URL" "$LEASE" "$SERVER" "$MODEL_SHA_NOW" "$BIN_SHA_NOW" <<'PY'
import datetime as dt, json, sys
path, uuid, model, base, lease, pid, msha, bsha = sys.argv[1:]
json.dump({"schema": "d3c_proposer_attestation/v1", "host": "TASL-7",
           "gpu_uuid": uuid, "gpu_model": model, "base_url": base,
           "lease_path": lease, "lease_held": True, "pid": int(pid),
           "model_file_sha256": msha, "server_build_sha256": bsha,
           "observed_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
          open(path, "w"), sort_keys=True, indent=1)
PY

python3 - "$OUT/proposer-identity.json" "$BASE_URL" "$MODEL_SHA_NOW" "$BIN_SHA_NOW" <<'PY'
import json, sys
path, base, msha, bsha = sys.argv[1:]
json.dump({"model": "gemma4_31b", "base_url": base,
           "model_file_sha256": msha, "server_build_sha256": bsha,
           "context_tokens": 32768, "thinking": False,
           "schema": "manager_proposal/v2-diff", "cache_prompt": False},
          open(path, "w"), sort_keys=True, indent=1)
PY

# --- record the REAL adapter argv (bind .51, routable .50, actual llama pid) ---
python3 - "$OUT/adapter-argv.json" "$ADAPTER" "$BIND" "$APORT" "$SERVER" "$LEASE" "$BASE_URL" "$ADAPTER_PID" <<'PY'
import json, sys
path, adapter, bind, aport, pid, lease, base, apid = sys.argv[1:]
json.dump({"argv": ["python3", adapter, "--bind", bind, "--port", aport,
                    "--pid", pid, "--lease", lease],
           "adapter_pid": int(apid), "llama_pid": int(pid),
           "bind": bind, "routable_base_url": base, "upstream": "127.0.0.1:8095"},
          open(path, "w"), sort_keys=True, indent=1)
PY

# --- start the bound proposer auto-release watchdog (exact bound argv) ---
setsid python3 "$WATCHDOG" --proposer-dir "$OUT" --lease "$LEASE" --bind "$BIND" \
  --port "$WPORT" --token-file "$OUT/release-token.txt" \
  > "$OUT/watchdog.log" 2>&1 &
WATCHDOG_PID_LAUNCH=$!
note "release watchdog launched pid $WATCHDOG_PID_LAUNCH"
wready=0
for i in $(seq 1 60); do
  if curl -fsS --max-time 5 "http://${BIND}:${WPORT}/health" > "$OUT/watchdog-health.json" 2>"$OUT/watchdog-health.err"; then
    wready=1; note "watchdog health ready after ${i}s"; break
  fi
  kill -0 "$WATCHDOG_PID_LAUNCH" 2>/dev/null || { tail -40 "$OUT/watchdog.log"; fail "watchdog exited before health"; }
  sleep 1
done
test "$wready" = 1 || fail "watchdog health timeout"
python3 - "$OUT/watchdog-health.json" "$OUT/watchdog.pid" "$OUT" "$LEASE" <<'PY'
import json, sys
health_path, pid_path, proposer_dir, lease = sys.argv[1:]
h = json.load(open(health_path))
assert h.get("status") == "ok", h
assert h.get("proposer_dir") == proposer_dir, h
assert h.get("lease_path") == lease, h
assert isinstance(h.get("pid"), int) and h["pid"] > 0, h
open(pid_path, "w").write(str(h["pid"]) + "\n")
print("WATCHDOG_HEALTH_OK", json.dumps(h, sort_keys=True))
PY

nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader > "$OUT/gpu-after.csv"
nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory --format=csv,noheader > "$OUT/gpu-apps.csv"
{
  echo "task compute/20261213-10 G8-1 (fresh TASL-7 proposer + release watchdog attestation)"
  echo "remote_name d3c-proposer-watchdog-20261215a"
  echo "host $(hostname)"
  echo "lease $LEASE"
  echo "gpu_uuid $GPU_UUID"
  echo "server_pid $SERVER"
  echo "adapter_pid $ADAPTER_PID"
  echo "watchdog_pid $(cat "$OUT/watchdog.pid")"
  echo "adapter_bind $BIND"
  echo "routable_base_url $BASE_URL"
  echo "watchdog_bind ${BIND}:${WPORT}"
  echo "adapter_sha256 $ADAPTER_SHA"
  echo "watchdog_sha256 $WATCHDOG_SHA"
  echo "model_sha256 $MODEL_SHA_NOW"
  echo "server_build_sha256 $BIN_SHA_NOW"
  echo "observed_utc $(python3 -c 'import json;print(json.load(open("'"$OUT"'/proposer-attestation.json"))["observed_utc"])')"
  echo "adapter_argv $(cat "$OUT/adapter-argv.json")"
  echo "watchdog_health $(cat "$OUT/watchdog-health.json")"
  echo "health $(cat "$OUT/adapter-health.json")"
} > "$OUT/run-record.txt"
sha256sum "$OUT/proposer-attestation.json" "$OUT/proposer-identity.json" "$OUT/adapter-argv.json" "$OUT/watchdog-health.json" "$ROOT/token-presence.json" "$OUT/gpu-lease.json" > "$OUT/SHA256SUMS"
echo "D3C_PROPOSER_WATCHDOG_READY $(date -u +%FT%TZ)" > "$OUT/DONE"
note "READY attestation=$(sha256sum "$OUT/proposer-attestation.json" | awk '{print $1}') watchdog_pid=$(cat "$OUT/watchdog.pid")"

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
