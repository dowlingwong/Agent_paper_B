#!/bin/bash
# compute/20261202-08 attempt 2 — clean E2 a03 same-host preflight on deepthought2.
# Synthetic only: no pilot root, no manager call, no CPU execution, no roster claim.
set -euo pipefail

D=/ceph/dwong/paperc_a03_20261202
P=$D/preflight6
CAP=$P/captures
LOG=$P/logs
ATTEMPT=${ATTEMPT:-20261202T2136Z-a03-preflight6}
GPU=GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa
B=$D/opt/llama.cpp/build/bin
M=$D/models/google_gemma-4-31B-it-Q4_K_M.gguf
L=$D/r1_locks/gpu0.lock
U=http://127.0.0.1:18095
SRV=""
WATCH=""

mkdir -p "$CAP" "$LOG" "$P/receipts"
exec >> "$LOG/preflight6.log" 2>&1
echo "PREFLIGHT6_START $(date -u +%FT%TZ) attempt=$ATTEMPT"

cleanup() {
  rc=$?
  if [ -n "${SRV:-}" ]; then kill -CONT "$SRV" 2>/dev/null || true; kill -TERM "$SRV" 2>/dev/null || true; fi
  if [ -n "${WATCH:-}" ]; then kill -TERM "$WATCH" 2>/dev/null || true; fi
  sleep 1
  if [ -n "${SRV:-}" ]; then kill -KILL "$SRV" 2>/dev/null || true; fi
  if [ -n "${WATCH:-}" ]; then kill -KILL "$WATCH" 2>/dev/null || true; fi
  echo "PREFLIGHT6_EXIT rc=$rc $(date -u +%FT%TZ)"
  exit $rc
}
trap cleanup EXIT

# ---- precondition checks (read-only) ---------------------------------------
echo "--- preconditions $(date -u +%FT%TZ) ---"
uptime
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader | tee "$CAP/gpu_apps_before.txt"
if pgrep -f "$B/llama-server" >/dev/null; then echo "STOP existing llama-server"; exit 2; fi
if pgrep -f 'e2_route_watch.py' >/dev/null; then echo "STOP existing watcher"; exit 2; fi
if curl -sf --max-time 3 "$U/health" >/dev/null; then echo "STOP port 18095 already serving"; exit 3; fi
( exec 9>"$L"; flock -n 9 ) || { echo "STOP lease held before start"; exit 4; }
df -h /ceph | tail -1

# ---- server: the exact final argv, lease held by the server process --------
echo "--- start server $(date -u +%FT%TZ) ---"
(
  exec 9>"$L"
  flock -n 9
  exec taskset -c 0-62 env CUDA_VISIBLE_DEVICES="$GPU" "$B/llama-server" \
    -m "$M" --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja \
    --chat-template-kwargs '{"enable_thinking":false}' \
    --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
) >> "$LOG/server.log" 2>&1 &
SRV=$!
echo "SERVER_PID=$SRV"
for _ in $(seq 1 180); do
  if curl -sf --max-time 3 "$U/health" >/dev/null; then break; fi
  sleep 2
done
curl -sf --max-time 5 "$U/health" | tee "$CAP/health.json"; echo
kill -0 "$SRV"
echo "--- server ready $(date -u +%FT%TZ) pid=$SRV ---"
ps -p "$SRV" -o pid,ppid,etime,cmd --no-headers | tee "$CAP/server_ps.txt"
taskset -pc "$SRV" | tee "$CAP/server_affinity.txt"
python3 - "$SRV" "$ATTEMPT" <<'PY'
import json, os, sys, time
pid = int(sys.argv[1]); attempt = sys.argv[2]
D = "/ceph/dwong/paperc_a03_20261202"
raw = open(f"/proc/{pid}/stat").read()
start = int(raw.rsplit(")", 1)[1].split()[19])
gguf = D + "/models/google_gemma-4-31B-it-Q4_K_M.gguf"
srv = D + "/opt/llama.cpp/build/bin/llama-server"
def ident(p):
    st = os.stat(p)
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "inode": st.st_ino}
lib = open(D + "/receipts/libs_sha256.txt").read().split()[0]
identity = {
 "attempt_id": attempt,
 "base_url": "http://127.0.0.1:18095/v1",
 "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
 "compute_job_id": "e2-a03-preflight6-server-20261202",
 "cpu_host": os.uname().nodename,
 "gguf_identity": ident(gguf),
 "gguf_path": gguf,
 "gguf_sha256": "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
 "gpu_uuid": "GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa",
 "lease_path": D + "/r1_locks/gpu0.lock",
 "proposer_account": "dwong",
 "proposer_host": "deepthought2",
 "remote_port": 18095,
 "route": "same-host loopback between worker and proposer on deepthought2 (a03 preflight attempt 6)",
 "server_host": "deepthought2",
 "server_identity": ident(srv),
 "server_libraries_sha256": lib,
 "server_path": srv,
 "server_pid": pid,
 "server_process_started": start,
 "server_settings": {"bind_host": "127.0.0.1", "cache_prompt": False,
   "cache_type_k": "q8_0", "cache_type_v": "q8_0", "context": 32768,
   "enable_thinking": False, "gpu_layers": 999, "jinja": True, "parallel": 1},
 "server_sha256": "1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609",
}
json.dump(identity, open(D + "/preflight6/receipts/identity.json", "w"), indent=1, sort_keys=True)
assert start > 0, "bad start ticks"
print("IDENTITY_OK", pid, start)
PY

# the server must be visible as a compute process before the watcher attests it
MAPPED=0
for _ in $(seq 1 30); do
  if nvidia-smi --query-compute-apps=pid --format=csv,noheader | tr -d " " | grep -qx "$SRV"; then MAPPED=1; break; fi
  sleep 0.5
done
[ "$MAPPED" = "1" ] || { echo "STOP server pid not listed by nvidia-smi"; nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader; exit 7; }
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader | tee "$CAP/gpu_apps_at_ready.txt"


# ---- watcher admission -----------------------------------------------------
echo "--- start watcher $(date -u +%FT%TZ) ---"
rm -f "$P/receipts/admission.json"
taskset -c 0-62 env PYTHONPATH="$D/paper/paperC/src" PYTHONDONTWRITEBYTECODE=1 \
  python3 "$D/paper/paperC/scripts/e2_route_watch.py" \
    --receipt "$P/receipts/admission.json" \
    --identity "$P/receipts/identity.json" \
    --base-url http://127.0.0.1:18095/v1 \
    --attempt-id "$ATTEMPT" --expected-model gemma4_31b \
    --load-ceiling 64 --affinity-size 63 --interval 3 >> "$LOG/watcher.log" 2>&1 &
WATCH=$!
echo "WATCHER_PID=$WATCH"
taskset -pc "$WATCH" || true
READY=0
for _ in $(seq 1 40); do
  if [ -s "$P/receipts/admission.json" ] && \
     python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("route_state")=="ready" else 1)' "$P/receipts/admission.json"; then
    READY=1; break
  fi
  sleep 0.5
done
[ "$READY" = "1" ] || { echo "STOP watcher did not reach ready"; cat "$P/receipts/admission.json" 2>/dev/null || true; exit 5; }
cp "$P/receipts/admission.json" "$CAP/admission_ready.json"
echo "READY $(date -u +%FT%TZ)"
uptime | tee "$CAP/load_at_ready.txt"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader | tee "$CAP/gpu_at_ready.txt"
ps -p "$SRV","$WATCH" -o pid,etime,cmd --no-headers | tee "$CAP/procs_at_ready.txt"

sleep 1
# ---- model listing and a real completion on the admitted server ------------
curl -sf --max-time 10 "$U/v1/models" | tee "$CAP/models.json"; echo
cat > "$CAP/request.json" <<'JSON'
{"model":"gemma4_31b","messages":[{"role":"user","content":"Reply with exactly OK and nothing else."}],"max_tokens":16,"temperature":0.2,"seed":10901000,"cache_prompt":false}
JSON
REQ_UTC=$(date -u +%FT%T.%NZ); REQ_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
echo "--- completion request $REQ_UTC mono=$REQ_NS ---"
CODE=$(curl -sS --max-time 120 -o "$CAP/model_reply.json" -w '%{http_code}' \
  -H 'Content-Type: application/json' --data @"$CAP/request.json" "$U/v1/chat/completions")
RESP_UTC=$(date -u +%FT%T.%NZ); RESP_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
echo "HTTP $CODE $RESP_UTC mono=$RESP_NS"
printf 'http_status=%s\nrequest_utc=%s\nresponse_utc=%s\nrequest_monotonic_ns=%s\nresponse_monotonic_ns=%s\n' \
  "$CODE" "$REQ_UTC" "$RESP_UTC" "$REQ_NS" "$RESP_NS" > "$CAP/reply_meta.txt"
cat "$CAP/reply_meta.txt"
[ "$CODE" = "200" ]

# ---- revocation by SIGSTOP on our bound server, machine-timed --------------
sleep 2
INJ_UTC=$(date -u +%FT%T.%NZ); INJ_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
echo "--- SIGSTOP $SRV at $INJ_UTC mono=$INJ_NS ---"
kill -STOP "$SRV"
REV=0
for _ in $(seq 1 200); do
  if [ -s "$P/receipts/admission.json" ] && \
     python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("route_state")=="revoked" else 1)' "$P/receipts/admission.json"; then
    REV=1; break
  fi
  sleep 0.1
done
REV_UTC=$(date -u +%FT%T.%NZ); REV_NS=$(python3 -c 'import time; print(time.monotonic_ns())')
python3 - "$INJ_UTC" "$INJ_NS" "$REV_UTC" "$REV_NS" "$P/receipts/admission.json" "$P/receipts/revocation_timing.json" <<'PY'
import json, sys
inj_utc, inj_ns, rev_utc, rev_ns, receipt, out = sys.argv[1:7]
d = json.load(open(receipt))
value = {
 "injection": "SIGSTOP on the bound llama-server",
 "injection_utc": inj_utc, "injection_monotonic_ns": int(inj_ns),
 "observed_utc": rev_utc, "observed_monotonic_ns": int(rev_ns),
 "elapsed_ns": int(rev_ns) - int(inj_ns),
 "elapsed_s": (int(rev_ns) - int(inj_ns)) / 1e9,
 "receipt_checked_utc": d.get("checked_utc"),
 "receipt_checked_monotonic_ns": d.get("checked_monotonic_ns"),
 "route_state": d.get("route_state"), "route_generation": d.get("route_generation"),
 "revocation_kind": d.get("revocation_kind"), "route_reason": d.get("route_reason"),
}
json.dump(value, open(out, "w"), indent=1, sort_keys=True)
print(json.dumps(value, indent=1, sort_keys=True))
PY
[ "$REV" = "1" ] || { echo "STOP watcher did not revoke"; exit 6; }
cp "$P/receipts/admission.json" "$CAP/admission_revoked.json"
cat "$P/receipts/revocation_timing.json"

# ---- clean stop: our processes only ---------------------------------------
echo "--- clean stop $(date -u +%FT%TZ) ---"
kill -CONT "$SRV" || true
sleep 1
kill -TERM "$SRV" 2>/dev/null || true
kill -TERM "$WATCH" 2>/dev/null || true
for _ in $(seq 1 60); do kill -0 "$SRV" 2>/dev/null || break; sleep 0.5; done
kill -KILL "$SRV" 2>/dev/null || true
kill -KILL "$WATCH" 2>/dev/null || true
wait "$SRV" 2>/dev/null || true
wait "$WATCH" 2>/dev/null || true
sleep 1
{
 echo "=== utc ==="; date -u
 echo "=== our matching procs ==="; ps -eo pid,comm,args | awk '$2=="llama-server" || $0 ~ /[e]2_route_watch.py/ {print}' | grep -v awk || echo NONE
 echo "=== port ==="; (ss -ltnp 2>/dev/null | grep 18095) || echo CLOSED
 echo "=== lease ==="; ( exec 9>"$L"; flock -n 9 && echo FREE ) || echo HELD
 echo "=== gpu ==="; nvidia-smi --query-gpu=index,uuid,memory.used --format=csv,noheader
 echo "=== compute apps ==="; nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader
} | tee "$CAP/stop_capture.txt"

echo "PREFLIGHT6_PASS $(date -u +%FT%TZ)"
trap - EXIT
exit 0
