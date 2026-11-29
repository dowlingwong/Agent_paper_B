#!/bin/bash
# compute/20261129-20 engineering proof: the D.3a driver's card binding on Ada.
#
# ENGINEERING_ONLY.  No campaign, chunk, audit, label or evaluation value is read.
# Run as zli538 on ucrtasl from the record copy at $BASE/record.  The production run id
# d3a-prod-20261128-a is not used; the engineering id is d3a-eng-driverfix-20261129-a.
#
# Three proofs:
#   1. success: the reviewed driver with RUN_CHUNK=0 takes gpu7.lock, derives index 7,
#      starts a live llama-server on card 7 and the endpoint guard passes every check.
#   2. refusal, uuid mismatch: the same driver with D3A_GPU_LEASE=gpu6.lock refuses at
#      rc 87 before any lease or server (manifest UUID is card 7).
#   3. refusal, server on another card: a live server deliberately pinned to card 6,
#      under the card-7 lease and manifest, is refused by the endpoint guard at rc 90
#      (compute_app_uuid) before any chunk.
set -uo pipefail

BASE=/data1/zli538/paperb_d3a_20261129/work/d3a_driverfix_20261129
REC="$BASE/record"
PY=/data1/zli538/paperb_d3a_20261129/venv/bin/python
SHIM=/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada
GPU_LEASE=/data1/zli538/r1_locks/gpu7.lock
CPU_LEASE=/data1/zli538/r1_locks/cpus-64-79.lock
GPU6_LEASE=/data1/zli538/r1_locks/gpu6.lock
CPU=64-79
PORT=8095
DRIVER="$REC/production_driver.sh"
ENG_ID=d3a-eng-driverfix-20261129-a

status() { echo "$(date -u +%FT%TZ) $*" | tee -a "$BASE/proof.status.log"; }
seal() {
  ( cd "$1" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
}

mkdir -p "$BASE/captures"

# Preconditions: the card-7 and card-6 leases are free, both cards are empty, and no
# P.4/D.3/E-INT process of ours is running.  P.4 has first call on Ada.
{
  echo "eng_id=$ENG_ID"
  echo "started_utc=$(date -u +%FT%TZ)"
  echo "host=$(hostname)"
  echo "user=$(id -un)"
  echo "driver=$DRIVER"
  echo "driver_sha256=$(sha256sum "$DRIVER" | cut -d' ' -f1)"
  echo "manifest_sha256=$(sha256sum "$REC/manifest.json" | cut -d' ' -f1)"
  echo "gpu7_lease_free=$(flock -n "$GPU_LEASE" -c true && echo yes || echo no)"
  echo "gpu6_lease_free=$(flock -n "$GPU6_LEASE" -c true && echo yes || echo no)"
  nvidia-smi --query-gpu=index,uuid,memory.used,utilization.gpu --format=csv,noheader
  echo "--- compute apps ---"
  nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader
  echo "--- our pre-existing p4/d3/eint processes ---"
  pgrep -u zli538 -af 'p4_|d3a|eint_' || echo none
} > "$BASE/captures/preconditions.txt" 2>&1

# ---------------------------------------------------------------------------
# 1. SUCCESS: live server on card 7 through the reviewed driver.
# ---------------------------------------------------------------------------
V="$BASE/captures/success"
mkdir -p "$V"
cp -p "$REC/observed.json" "$V/observed_a01.json" 2>/dev/null || true
export D3A_B="$BASE"
export DRIVER_CAPTURE_DIR="$V"
export RUN_CHUNK=0
unset D3A_GPU_LEASE || true
bash "$DRIVER" > "$V/driver.log" 2>&1
rc=$?
echo "$rc" > "$V/DRIVER_EXIT"
cp -p "$REC/observed.json" "$V/observed_card7.json" 2>/dev/null || true
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader > "$V/compute_apps_after.txt" 2>&1
seal "$V"
status "success driver_rc=$rc capture=$V"

# ---------------------------------------------------------------------------
# 2. REFUSAL: lease names card 6, manifest names card 7 -> rc 87 before any server.
# ---------------------------------------------------------------------------
V="$BASE/captures/refusal_uuid"
mkdir -p "$V"
export D3A_B="$BASE"
export DRIVER_CAPTURE_DIR="$V"
export RUN_CHUNK=0
export D3A_GPU_LEASE="$GPU6_LEASE"
bash "$DRIVER" > "$V/driver.log" 2>&1
rc=$?
echo "$rc" > "$V/DRIVER_EXIT"
unset D3A_GPU_LEASE
nvidia-smi --query-gpu=index,uuid --format=csv,noheader > "$V/gpus.txt" 2>&1
seal "$V"
status "refusal_uuid driver_rc=$rc capture=$V"

# ---------------------------------------------------------------------------
# 3. REFUSAL: a live server deliberately on card 6 under the card-7 lease/manifest.
# ---------------------------------------------------------------------------
V="$BASE/captures/refusal_wrongcard"
mkdir -p "$V"
cp -p "$BASE/captures/success/observed_card7.json" "$V/observed_card7.json"
cd "$BASE/repo" || exit 90
exec 8>"$CPU_LEASE"
flock -n 8 || { echo "cpu lease busy" > "$V/leases.txt"; exit 75; }
exec 9>"$GPU_LEASE"
flock -n 9 || { echo "gpu lease busy" > "$V/leases.txt"; exit 76; }
echo "cpu=$CPU_LEASE gpu=$GPU_LEASE wrapper=$$" > "$V/leases.txt"

mapfile -t SERVER_ARGV < <("$PY" -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["route"]["server_argv"]))' "$REC/manifest.json")
printf '%q ' "${SERVER_ARGV[@]}" > "$V/server_argv.txt"; echo >> "$V/server_argv.txt"

# CUDA_VISIBLE_DEVICES=6 is the deliberate fault this proof must catch.
CUDA_VISIBLE_DEVICES=6 taskset -c "$CPU" "${SERVER_ARGV[@]}" > "$V/server.log" 2>&1 &
SPID=$!
echo "$SPID" > "$V/server.pid"
READY=0
for _ in $(seq 1 240); do
  if curl -sf --max-time 1 "http://127.0.0.1:$PORT/props" > "$V/props.json" 2>/dev/null; then
    READY=1; break
  fi
  sleep 0.5
done
echo "server_ready=$READY pid=$SPID" | tee -a "$V/status.log"
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader > "$V/compute_apps.txt" 2>&1
nvidia-smi -i 6 --query-gpu=index,uuid --format=csv,noheader > "$V/card6_uuid.txt" 2>&1
nvidia-smi -i 7 --query-gpu=index,uuid --format=csv,noheader > "$V/card7_uuid.txt" 2>&1

PYTHONPATH="$SHIM" "$PY" -B -m r1.c3.d3.endpoint_guard \
  --manifest "$REC/manifest.json" --observed "$V/observed_card7.json" \
  --server-pid "$SPID" --host 127.0.0.1 --port "$PORT" \
  --lease-path "$GPU_LEASE" --lease-fd 9 \
  --out "$V/endpoint_check_wrongcard.json" > "$V/guard.out" 2> "$V/guard.err"
grc=$?
echo "$grc" > "$V/GUARD_EXIT"
kill -TERM "$SPID" 2>/dev/null || true
wait "$SPID" 2>/dev/null || true
sleep 1
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader > "$V/compute_apps_after.txt" 2>&1
seal "$V"
status "refusal_wrongcard guard_rc=$grc capture=$V"

status "proof_done success_rc=$(cat "$BASE/captures/success/DRIVER_EXIT") uuid_refusal_rc=$(cat "$BASE/captures/refusal_uuid/DRIVER_EXIT") wrongcard_guard_rc=$(cat "$BASE/captures/refusal_wrongcard/GUARD_EXIT")"
