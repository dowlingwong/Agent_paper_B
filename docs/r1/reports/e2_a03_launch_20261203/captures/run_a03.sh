#!/bin/bash
# compute/20261203-03 -- Paper C E2 a03 production launch on deepthought2.
# Signed note: docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md
# Spec: PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json (outside the code checkout).
set -uo pipefail

D=/ceph/dwong/paperc_a03_20261202
P=$D/paper
SPEC=$D/spec/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json
H=/work/dwong/paperb/src/autoresearch_harness
ATTEMPT=20261201T1430Z-a03
JOB=e2-a03-runner-20261203
GPU=GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa
B=$D/opt/llama.cpp/build/bin
M=$D/models/google_gemma-4-31B-it-Q4_K_M.gguf
L=$D/r1_locks/gpu0.lock
U=http://127.0.0.1:18095
ADM=/ceph/dwong/paperc_digits_e2_dispatch_${ATTEMPT}/admission.json
OUT=$D/prod
LOG=$D/logs/a03-prod.log
SRV=""
WATCH=""

mkdir -p "$OUT/receipts" "$D/logs"
exec >> "$LOG" 2>&1

say() { echo "[$(date -u +%FT%TZ)] $*"; }

cleanup() {
  local rc=$?
  say "CLEANUP start rc=$rc"
  if [ -n "${SRV:-}" ]; then kill -CONT "$SRV" 2>/dev/null || true; kill -TERM "$SRV" 2>/dev/null || true; fi
  if [ -n "${WATCH:-}" ]; then kill -TERM "$WATCH" 2>/dev/null || true; fi
  sleep 1
  if [ -n "${SRV:-}" ]; then kill -KILL "$SRV" 2>/dev/null || true; fi
  if [ -n "${WATCH:-}" ]; then kill -KILL "$WATCH" 2>/dev/null || true; fi
  sleep 1
  {
    echo "=== utc ==="; date -u
    echo "=== our procs ==="; ps -eo pid,args | awk '/[l]lama-server|[e]2_route_watch.py/ {print}' || true
    echo "=== port ==="; (ss -ltnp 2>/dev/null | grep 18095) || echo CLOSED
    echo "=== lease ==="; ( exec 9>"$L"; flock -n 9 && echo FREE ) || echo HELD
    echo "=== gpu ==="; nvidia-smi --query-gpu=index,uuid,memory.used --format=csv,noheader
    echo "=== apps ==="; nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader
  } > "$OUT/receipts/stop_capture.txt" 2>&1
  say "CLEANUP done"
  exit $rc
}
trap cleanup EXIT

say "A03_START attempt=$ATTEMPT job=$JOB host=$(hostname)"

# ---- preconditions ---------------------------------------------------------
say "=== preconditions ==="
uptime
nvidia-smi --query-gpu=index,uuid,memory.used,memory.total --format=csv,noheader
GPU0_USED=$(nvidia-smi -i 0 --query-gpu=memory.used --format=csv,noheader,nounits | tr -d ' ')
GPU0_UUID=$(nvidia-smi -i 0 --query-gpu=uuid --format=csv,noheader | tr -d ' ')
[ "$GPU0_USED" -lt 50 ] || { say "STOP card0 not empty: $GPU0_USED MiB"; exit 2; }
[ "$GPU0_UUID" = "$GPU" ] || { say "STOP card0 uuid $GPU0_UUID != $GPU"; exit 2; }
if pgrep -f "[l]lama-server" >/dev/null; then say "STOP llama-server already running"; exit 2; fi
if pgrep -f '[e]2_route_watch.py' >/dev/null; then say "STOP watcher already running"; exit 2; fi
if curl -sf --max-time 3 "$U/health" >/dev/null; then say "STOP port 18095 already serving"; exit 2; fi
( exec 9>"$L"; flock -n 9 ) || { say "STOP lease held before start"; exit 2; }
for path in "/ceph/dwong/paperc_digits_e2/$ATTEMPT" "/tmp/paperc_digits_e2_$ATTEMPT" "/ceph/srv/dwong/paperb/paperc_digits_e2/$ATTEMPT" "$ADM"; do
  if [ -e "$path" ] || [ -L "$path" ]; then say "STOP path exists: $path"; exit 2; fi
done
cd "$P" || exit 2
git fetch origin || { say "STOP fetch failed"; exit 2; }
[ "$(git rev-parse HEAD)" = b4f14a2b0b2c6ab23d5545302c7355848d5ceb3f ] || { say "STOP code HEAD"; exit 2; }
[ -z "$(git status --porcelain)" ] || { say "STOP code checkout dirty"; exit 2; }
[ "$(sha256sum < "$SPEC" | cut -d' ' -f1)" = 4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088 ] || { say "STOP spec sha"; exit 2; }
[ "$(git -C "$H" rev-parse HEAD)" = a3fedbbd44309b3fdf99d853ad841b9ec2c299e2 ] || { say "STOP harness pin"; exit 2; }
[ -z "$(git -C "$H" status --porcelain)" ] || { say "STOP harness dirty"; exit 2; }
[ -z "$(git -C "$H" ls-files --others --ignored --exclude-standard -- src nodes/digits_mlp configs/nodes)" ] || { say "STOP harness injected files"; exit 2; }
[ "$(sha256sum "$M" | cut -d' ' -f1)" = 2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75 ] || { say "STOP gguf sha"; exit 2; }
[ "$(sha256sum "$B/llama-server" | cut -d' ' -f1)" = 1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609 ] || { say "STOP server sha"; exit 2; }
remote_main=$(git ls-remote origin refs/heads/main | cut -f1)
[ "$remote_main" = "$(git rev-parse refs/remotes/origin/main)" ] || { say "STOP origin/main stale"; exit 2; }
git show origin/main:docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md | grep -qx 'approved: true' || { say "STOP note not approved"; exit 2; }
git show origin/main:docs/r1/PLAN.md | grep -q '^| R1-PAPERC-E2-A03-LAUNCH |' || { say "STOP PLAN row missing"; exit 2; }
say "PRECONDITIONS_PASS"

export PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:$PATH"
export PYTHONPATH="$P/paperC/src" PYTHONDONTWRITEBYTECODE=1
export AR_HARNESS_ROOT="$H" LLAMACPP_BASE_URL="$U/v1"
export LLAMACPP_CACHE_PROMPT=false
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

# ---- server under the exclusive gpu0 lease --------------------------------
say "=== start server ==="
(
  exec 9>"$L"
  flock -n 9
  exec taskset -c 0-62 env CUDA_VISIBLE_DEVICES="$GPU" "$B/llama-server" \
    -m "$M" --host 127.0.0.1 --port 18095 -ngl 999 -c 32768 -np 1 --jinja \
    --chat-template-kwargs '{"enable_thinking":false}' \
    --cache-type-k q8_0 --cache-type-v q8_0 --alias gemma4_31b --no-webui
) >> "$D/logs/a03-server.log" 2>&1 &
SRV=$!
say "SERVER_PID=$SRV"
for _ in $(seq 1 180); do curl -sf --max-time 3 "$U/health" >/dev/null && break; sleep 2; done
curl -sf --max-time 5 "$U/health" >/dev/null || { say "STOP server health"; exit 3; }
kill -0 "$SRV" || { say "STOP server not alive"; exit 3; }
say "SERVER_READY pid=$SRV"
taskset -pc "$SRV" || true

MAPPED=0
for _ in $(seq 1 30); do
  if nvidia-smi --query-compute-apps=pid --format=csv,noheader | tr -d ' ' | grep -qx "$SRV"; then MAPPED=1; break; fi
  sleep 0.5
done
[ "$MAPPED" = 1 ] || { say "STOP server not listed by nvidia-smi"; exit 3; }
nvidia-smi --query-compute-apps=pid,gpu_uuid,used_memory --format=csv,noheader > "$OUT/receipts/gpu_apps_at_ready.txt"

python3 - "$SRV" "$ATTEMPT" "$JOB" <<'PY'
import json, os, sys, time
pid = int(sys.argv[1]); attempt = sys.argv[2]; job = sys.argv[3]
D = "/ceph/dwong/paperc_a03_20261202"
spec = json.load(open(D + "/spec/PAPERC_DIGITS_E2_PILOT_A03_SPEC_20261202.json"))
prop = spec["proposer"]

def ident(path):
    st = os.stat(path)
    return {"size": st.st_size, "mtime_ns": st.st_mtime_ns, "inode": st.st_ino}

raw = open(f"/proc/{pid}/stat").read()
start = int(raw.rsplit(")", 1)[1].split()[19])
gguf = prop["gguf_path"]; srv = prop["server_path"]
gi = ident(gguf); si = ident(srv)
lib = open(D + "/receipts/libs_sha256.txt").read().split()[0]
identity = {
    "affinity": list(range(63)),
    "attempt_id": attempt,
    "base_url": prop["base_url"],
    "checked_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    "compute_job_id": job,
    "cpu_host": os.uname().nodename,
    "expected_model": "gemma4_31b",
    "gguf_identity": dict(gi),
    "gguf_path": gguf,
    "gguf_path_identity": dict(gi),
    "gguf_sha256": prop["gguf_sha256"],
    "gpu_uuid": prop["gpu_uuid"],
    "lease_path": prop["lease_path"],
    "proposer_account": prop["account"],
    "proposer_host": prop["host"],
    "remote_port": prop["remote_port"],
    "route": prop["route"],
    "server_host": os.uname().nodename,
    "server_identity": dict(si),
    "server_libraries_sha256": prop["server_libraries_sha256"],
    "server_path": srv,
    "server_path_identity": dict(si),
    "server_pid": pid,
    "server_process_started": start,
    "server_settings": prop["server_settings"],
    "server_sha256": prop["server_sha256"],
}
with open(D + "/prod/receipts/identity.json", "w") as handle:
    json.dump(identity, handle, indent=1, sort_keys=True)
    handle.write("\n")
print("IDENTITY_OK", pid, start)
PY
[ $? -eq 0 ] || { say "STOP identity build"; exit 3; }

# ---- watcher admission ----------------------------------------------------
mkdir -p "$(dirname "$ADM")"
rm -f "$ADM"
say "=== start watcher ==="
taskset -c 0-62 python3 "$P/paperC/scripts/e2_route_watch.py" \
  --receipt "$ADM" --identity "$OUT/receipts/identity.json" \
  --base-url "$U/v1" --attempt-id "$ATTEMPT" --expected-model gemma4_31b \
  --load-ceiling 64 --affinity-size 63 --interval 3 >> "$D/logs/a03-watcher.log" 2>&1 &
WATCH=$!
say "WATCHER_PID=$WATCH"
READY=0
for _ in $(seq 1 60); do
  if [ -s "$ADM" ] && python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("route_state")=="ready" else 1)' "$ADM"; then READY=1; break; fi
  sleep 0.5
done
[ "$READY" = 1 ] || { say "STOP watcher not ready"; cat "$ADM" 2>/dev/null || true; exit 4; }
cp "$ADM" "$OUT/receipts/admission_ready.json"
say "ADMISSION_READY"

python3 - "$ADM" "$OUT/receipts/identity.json" <<'PY'
import json, sys
adm = json.load(open(sys.argv[1])); ident = json.load(open(sys.argv[2]))
assert adm.get("server_host") == ident["server_host"] == "deepthought2"
assert "supervisor_state_path" not in adm
assert adm.get("affinity") == list(range(63))
assert adm["gguf_identity"] == adm["gguf_path_identity"] == ident["gguf_identity"]
assert adm["server_identity"] == adm["server_path_identity"] == ident["server_identity"]
assert adm["server_pid"] == ident["server_pid"]
assert adm["compute_job_id"] == ident["compute_job_id"]
assert adm.get("paper_b_clear") is True and adm.get("route_state") == "ready"
print("IDENTITY_AGREES", adm["server_pid"], adm["watcher_pid"], adm["route_generation"])
PY
[ $? -eq 0 ] || { say "STOP admission identity mismatch"; exit 4; }

# ---- label-free runtime preflight ----------------------------------------
say "=== label-free preflight ==="
taskset -c 0-62 python3 -m paperc.e2_pilot_run --paper "$P" --spec "$SPEC" --window "$ADM" --preflight > "$OUT/receipts/preflight.out" 2>&1
PRE=$?
cat "$OUT/receipts/preflight.out"
[ "$PRE" -eq 0 ] || { say "STOP preflight rc=$PRE"; exit 5; }
say "PREFLIGHT_PASS"

# ---- recheck before dispatch ---------------------------------------------
for path in "/ceph/dwong/paperc_digits_e2/$ATTEMPT" "/tmp/paperc_digits_e2_$ATTEMPT" "/ceph/srv/dwong/paperb/paperc_digits_e2/$ATTEMPT"; do
  [ ! -e "$path" ] || { say "STOP path appeared: $path"; exit 6; }
done
( exec 9>"$L"; flock -n 9 ) && { say "STOP lease lost before dispatch"; exit 6; }
python3 - <<'PY' || { say "STOP load ceiling"; exit 6; }
import os, sys
load = os.getloadavg()[0]
print("LOAD", load)
sys.exit(0 if load <= 64 else 1)
PY
python3 -c 'import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get("route_state")=="ready" else 1)' "$ADM" || { say "STOP admission not ready"; exit 6; }
kill -0 "$SRV" || { say "STOP server died"; exit 6; }
kill -0 "$WATCH" || { say "STOP watcher died"; exit 6; }
say "DISPATCH_RECHECK_PASS"

# ---- dispatch -------------------------------------------------------------
say "=== launch ==="
taskset -c 0-62 python3 -m paperc.e2_pilot_run --paper "$P" --spec "$SPEC" --window "$ADM"
RC=$?
say "RUNNER_EXIT rc=$RC"
exit $RC
