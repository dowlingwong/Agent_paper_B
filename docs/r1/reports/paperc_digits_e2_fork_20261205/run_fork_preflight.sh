#!/bin/bash
# compute/20261206-01 — inert Paper C paired-fork preflight on deepthought2.
# No attempt roots, manager call, worker execution, charge or collection.
set -euo pipefail

D=/ceph/dwong/paperc_fork_preflight_20261205
RUN=${RUN:-attempt-1}
export RUN
P=$D/run/$RUN
CAP=$P/captures
LOG=$P/logs
ATTEMPT=20261205T0000Z-fork01
JOB=fork-preflight-20261205T0000Z-fork01
GPU=GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa
SRVBIN=/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server
GGUF=/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf
LEASE=/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock
PAPER=$D/paper
HARNESS=$D/autoresearch_harness
SPEC=$D/fork_spec_ec2fb159.json
VENV=/ceph/dwong/r1_prepare_20261025/venv
ADM=/ceph/dwong/paperc_digits_e2_fork/dispatch-$ATTEMPT/admission.json
U=http://127.0.0.1:18095
SRV=""
WATCH=""

mkdir -p "$CAP" "$LOG" "$P/receipts" "$(dirname "$ADM")" \
  /ceph/dwong/paperc_digits_e2_fork /ceph/srv/dwong/paperb/paperc_digits_e2_fork
exec >> "$LOG/preflight.log" 2>&1
echo "FORK_PREFLIGHT_START $(date -u +%FT%TZ) attempt=$ATTEMPT job=$JOB"
START_EPOCH=$(date +%s)

cleanup() {
  rc=$?
  echo "--- cleanup rc=$rc $(date -u +%FT%TZ) ---"
  if [ -n "${WATCH:-}" ]; then kill -TERM "$WATCH" 2>/dev/null || true; fi
  if [ -n "${SRV:-}" ]; then kill -CONT "$SRV" 2>/dev/null || true; kill -TERM "$SRV" 2>/dev/null || true; fi
  sleep 2
  if [ -n "${WATCH:-}" ]; then kill -KILL "$WATCH" 2>/dev/null || true; fi
  if [ -n "${SRV:-}" ]; then kill -KILL "$SRV" 2>/dev/null || true; fi
  wait "$SRV" 2>/dev/null || true
  wait "$WATCH" 2>/dev/null || true
  { nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader || true; } > "$CAP/gpu_apps_after.txt"
  { nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader || true; } > "$CAP/gpu_after.txt"
  { ( exec 9>"$LEASE"; flock -n 9 ) && echo LEASE_FREE || echo LEASE_HELD; } > "$CAP/lease_after.txt" 2>&1
  { curl -sf --max-time 3 "$U/health" >/dev/null && echo PORT_OPEN || echo PORT_CLOSED; } > "$CAP/port_after.txt" 2>&1
  { tmux has-session -t "$JOB" 2>/dev/null && echo SESSION_PRESENT || echo SESSION_ABSENT; } > "$CAP/tmux_after.txt" 2>&1
  for p in "/ceph/dwong/paperc_digits_e2_fork/$ATTEMPT" "/tmp/paperc_digits_e2_fork_$ATTEMPT" "/ceph/srv/dwong/paperb/paperc_digits_e2_fork/$ATTEMPT"; do
    if [ -e "$p" ] || [ -L "$p" ]; then echo "PRESENT $p"; else echo "ABSENT $p"; fi
  done > "$CAP/attempt_roots_after.txt"
  END_EPOCH=$(date +%s)
  echo "FORK_PREFLIGHT_ELAPSED_S=$((END_EPOCH-START_EPOCH))"
  echo "FORK_PREFLIGHT_EXIT rc=$rc $(date -u +%FT%TZ)"
  exit $rc
}
trap cleanup EXIT

echo "--- preconditions $(date -u +%FT%TZ) ---"
hostname | tee "$CAP/host.txt"
date -u +%FT%TZ | tee "$CAP/checked_utc.txt"
uptime | tee "$CAP/load_before.txt"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader | tee "$CAP/gpu_before.txt"
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader | tee "$CAP/gpu_apps_before.txt"
git -C "$PAPER" rev-parse HEAD | tee "$CAP/paper_commit.txt"
[ "$(git -C "$PAPER" rev-parse HEAD)" = "d5892031942b29b5b36e84011f6f3b2b29152466" ] || { echo "STOP paper checkout is not the bound commit"; exit 2; }
[ -z "$(git -C "$PAPER" status --porcelain)" ] || { echo "STOP paper checkout is not clean"; exit 2; }
[ "$(git -C "$HARNESS" rev-parse HEAD)" = "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2" ] || { echo "STOP harness checkout is not the bound commit"; exit 2; }
[ -z "$(git -C "$HARNESS" status --porcelain)" ] || { echo "STOP harness checkout is not clean"; exit 2; }
sha256sum "$SPEC" | tee "$CAP/spec.sha256"
if pgrep -f "$SRVBIN" >/dev/null; then echo "STOP existing llama-server"; exit 2; fi
if pgrep -f 'e2_route_watch.py' >/dev/null; then echo "STOP existing watcher"; exit 2; fi
if curl -sf --max-time 3 "$U/health" >/dev/null; then echo "STOP port 18095 already serving"; exit 3; fi
( exec 9>"$LEASE"; flock -n 9 ) || { echo "STOP lease held before start"; exit 4; }
for p in "/ceph/dwong/paperc_digits_e2_fork/$ATTEMPT" "/tmp/paperc_digits_e2_fork_$ATTEMPT" "/ceph/srv/dwong/paperb/paperc_digits_e2_fork/$ATTEMPT"; do
  if [ -e "$p" ] || [ -L "$p" ]; then echo "STOP attempt path exists: $p"; exit 9; fi
done
pgrep -af 'g5_tasl.py|audit_g5|d3_analysis|paperb_|p4_' | tee "$CAP/paper_b_procs_before.txt" || true
echo "PRECONDITIONS_OK"

echo "--- start server $(date -u +%FT%TZ) ---"
(
  exec 9>"$LEASE"
  flock -n 9
  exec taskset -c 0-62 env CUDA_VISIBLE_DEVICES="$GPU" "$SRVBIN" \
    -m "$GGUF" --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja \
    --chat-template-kwargs '{"enable_thinking":false}' \
    --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
) >> "$LOG/server.log" 2>&1 &
SRV=$!
echo "SERVER_PID=$SRV"
for _ in $(seq 1 240); do
  if curl -sf --max-time 3 "$U/health" >/dev/null; then break; fi
  sleep 2
done
curl -sf --max-time 5 "$U/health" | tee "$CAP/health.json"; echo
kill -0 "$SRV"
echo "--- server ready $(date -u +%FT%TZ) pid=$SRV ---"
ps -p "$SRV" -o pid,ppid,etime,cmd --no-headers | tee "$CAP/server_ps.txt"
grep Cpus_allowed_list /proc/$SRV/status | tee "$CAP/server_cpus_allowed.txt"
curl -sf --max-time 10 "$U/v1/models" | tee "$CAP/models.json"; echo

python3 - "$SRV" "$ATTEMPT" "$JOB" <<'PY' | tee "$CAP/identity_build.txt"
import json, os, sys, time
pid = int(sys.argv[1]); attempt = sys.argv[2]; job = sys.argv[3]
D = "/ceph/dwong/paperc_fork_preflight_20261205"
raw = open(f"/proc/{pid}/stat").read()
start = int(raw.rsplit(")", 1)[1].split()[19])
gguf = "/ceph/dwong/paperc_a03_20261202/models/google_gemma-4-31B-it-Q4_K_M.gguf"
srv = "/ceph/dwong/paperc_a03_20261202/opt/llama.cpp/build/bin/llama-server"
lease = "/ceph/dwong/paperc_a03_20261202/r1_locks/gpu0.lock"
def ident(p):
    st = os.stat(p)
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "inode": st.st_ino}
identity = {
 "attempt_id": attempt,
 "affinity": list(range(63)),
 "base_url": "http://127.0.0.1:18095/v1",
 "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
 "compute_job_id": job,
 "cpu_host": os.uname().nodename,
 "gguf_identity": ident(gguf),
 "gguf_path": gguf,
 "gguf_sha256": "2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75",
 "gpu_uuid": "GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa",
 "lease_path": lease,
 "paper_b_clear": True,
 "proposer_account": "dwong",
 "proposer_host": "deepthought2",
 "remote_port": 18095,
 "route": "R1 deepthought2 local loopback",
 "server_host": "deepthought2",
 "server_identity": ident(srv),
 "server_libraries_sha256": "88cf04cd8ef12bbcb23736d7e53b2b55353a12d0d3cde658e1748a0bb0bfbff4",
 "server_path": srv,
 "server_pid": pid,
 "server_process_started": start,
 "server_settings": {"bind_host": "127.0.0.1", "cache_prompt": False,
   "cache_type_k": "q8_0", "cache_type_v": "q8_0", "context": 32768,
   "enable_thinking": False, "gpu_layers": 999, "jinja": True, "parallel": 1},
 "server_sha256": "1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609",
}
json.dump(identity, open(D + "/run/" + os.environ.get("RUN", "attempt-1") + "/receipts/identity.json", "w"), indent=1, sort_keys=True)
assert start > 0
print("IDENTITY_OK", pid, start)
PY

echo "--- start watcher $(date -u +%FT%TZ) ---"
rm -f "$ADM"
taskset -c 0-62 env PYTHONPATH="$PAPER/paperC/src" PYTHONDONTWRITEBYTECODE=1 \
  "$VENV/bin/python3" "$PAPER/paperC/scripts/e2_route_watch.py" \
    --receipt "$ADM" \
    --identity "$P/receipts/identity.json" \
    --base-url http://127.0.0.1:18095/v1 \
    --attempt-id "$ATTEMPT" --expected-model gemma4_31b \
    --load-ceiling 64 --affinity-size 63 --interval 3 >> "$LOG/watcher.log" 2>&1 &
WATCH=$!
echo "WATCHER_PID=$WATCH"
READY=0
for _ in $(seq 1 60); do
  if [ -s "$ADM" ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("route_state")=="ready" else 1)' "$ADM"; then
    READY=1; break
  fi
  sleep 0.5
done
if [ "$READY" != "1" ]; then echo "STOP watcher did not reach ready"; cat "$ADM" 2>/dev/null || true; exit 5; fi
cp "$ADM" "$CAP/admission_ready.json"
sha256sum "$CAP/admission_ready.json" | tee "$CAP/admission_ready.sha256"
echo "READY $(date -u +%FT%TZ)"
sleep 1
grep Cpus_allowed_list /proc/$WATCH/status | tee "$CAP/watcher_affinity.txt"
grep Cpus_allowed_list /proc/$SRV/status | tee "$CAP/server_cpus_allowed_at_ready.txt"
uptime | tee "$CAP/load_at_ready.txt"
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader | tee "$CAP/gpu_at_ready.txt"
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader | tee "$CAP/gpu_apps_at_ready.txt"
ps -p "$SRV","$WATCH" -o pid,etime,cmd --no-headers | tee "$CAP/procs_at_ready.txt"

echo "--- inert preflight $(date -u +%FT%TZ) ---"
set +e
cd "$PAPER"
taskset -c 0-62 env \
  PATH="$VENV/bin:/usr/local/bin:/usr/bin:/bin" \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1 \
  LLAMACPP_CACHE_PROMPT=false \
  AR_HARNESS_ROOT="$HARNESS" \
  PYTHONPATH="$PAPER:$PAPER/paperC/src" \
  PYTHONDONTWRITEBYTECODE=1 \
  "$VENV/bin/python3" -B -m paperc.e2_fork_run \
    --preflight "$SPEC" > "$CAP/preflight.out" 2> "$CAP/preflight.err"
PRC=$?
set -e
echo "PREFLIGHT_RC=$PRC"
echo "--- stdout ---"; cat "$CAP/preflight.out"; echo
echo "--- stderr ---"; cat "$CAP/preflight.err"; echo
sha256sum "$CAP/preflight.out" | tee "$CAP/preflight.out.sha256"
[ "$PRC" = "0" ] || { echo "STOP preflight rc=$PRC"; exit 6; }
python3 - "$CAP/preflight.out" "$ATTEMPT" "$SPEC" "$PAPER" "$HARNESS" "$JOB" "$D" "$RUN" <<'PY'
import hashlib, json, os, sys, time
out, attempt, spec, paper, harness, job, D, run = sys.argv[1:9]
envelope = json.loads(open(out).read())
assert isinstance(envelope, dict) and set(envelope) == {"result"}, envelope
record = envelope["result"]
assert record.get("dispatch") is False, record
assert record.get("attempt_id") == attempt, record
assert record.get("paper_commit") == "d5892031942b29b5b36e84011f6f3b2b29152466", record
assert record.get("spec_sha256") == "ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026", record
assert record.get("manifest_sha256") == "055a64c8f5498fb1298d0ef11809aa9fc947cf3a876754a43648623b455e2d5d", record
def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()
value = {
 "result": "PASS", "dispatch": False, "attempt_id": attempt, "job": job,
 "paper_commit": record["paper_commit"], "harness_commit": "a3fedbbd44309b3fdf99d853ad841b9ec2c299e2",
 "spec_sha256": sha(spec), "manifest_sha256": record["manifest_sha256"],
 "preflight_stdout_sha256": sha(out), "preflight": record,
 "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
 "no_attempt_roots": True, "no_manager_call": True, "no_worker_execution": True,
 "worker_runtime": record.get("worker_runtime"),
}
json.dump(value, open(os.path.dirname(out) + "/RESULT.json", "w"), indent=1, sort_keys=True)
print("RESULT_JSON_OK")
PY

echo "--- server model listing after preflight $(date -u +%FT%TZ) ---"
curl -sf --max-time 10 "$U/v1/models" | tee "$CAP/models_after.json"; echo
ps -p "$SRV","$WATCH" -o pid,etime,cmd --no-headers | tee "$CAP/procs_after_preflight.txt"
echo "PREFLIGHT_DONE $(date -u +%FT%TZ)"
