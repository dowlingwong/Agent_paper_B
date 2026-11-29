#!/bin/bash
# D.3a revision 7 Ada-route production driver for the Ada direct SSH route (ENGINEERING; no campaign by default).
#
# The reviewed chunk and probe modules are used unchanged.  This wrapper supplies what the
# reviewed `launch_ssh.launch` helper does not supply on this host: the signed Ada-route venv and
# audit-package shim (fail-closed), the canonical CPU lease beside the GPU lease, the server
# lifetime, and the 20 GiB chunk scope with the signed CPUs 64-79 inherited by workers.
#
# ENVIRONMENT PIN (compute/20261129-01).  The rev6 pre-declaration §2 fixes the venv interpreter
# and the audit-shim tree.  `environment_pin.py` checks both hashes and the four package
# versions before any lease or server starts; a mismatch writes environment_check.json and
# exits 89.  No assertion can be bypassed by editing the driver alone: the expected values
# come from the manifest, whose sha256 every launch record pins.
#
# ENDPOINT GUARD (compute/20261128-23, reviewed at 4196ec47).  A readiness answer on /props is
# not proof that the endpoint belongs to the server this wrapper started.  Before the chunk,
# `r1.c3.d3.endpoint_guard` proves listener PID, /props model/context/slots, the compute-app
# GPU UUID and the canonical lease inode.  A mismatch writes STOP.json, seals the capture
# directory with SHA256SUMS and exits 90 before the chunk module is imported.
#
# CARD BINDING (compute/20261129-20).  The server must run on the card the canonical GPU lease
# names.  The a01 launch inherited an empty CUDA_VISIBLE_DEVICES, so llama-server silently fell
# back to the CPU and the endpoint guard refused at compute_app_pid (rc 90) before any chunk.
# This wrapper now derives the CUDA device index from `gpu<N>.lock`, cross-checks the manifest
# `route.gpu_uuid` against nvidia-smi for that index, and exports CUDA_VISIBLE_DEVICES for the
# probe, the server and the chunk.  A lease name that carries no index, an unreadable manifest
# UUID or a UUID mismatch writes gpu_binding.json and exits 87 before any lease or server.
#
# TEMPLATE: the executed endpoint proof is the rev5 record's endpoint_run.sh; the chunk branch
# below was not executed.  The rev6 engineering checks are environment_pin.py (both pins and a
# refusal case) and scope_affinity_check.sh (scope + inherited affinity).
set -uo pipefail

B="${D3A_B:-/data1/zli538/paperb_d3a_20261129/work/d3a_prod_ada_20261129}"
R="$B/record"
REPO="$B/repo"
V="${DRIVER_CAPTURE_DIR:-$B/driver_20261129}"
CHUNK_LAUNCH="${CHUNK_LAUNCH:-$R/launch_A0_digits_mlp_r0.json}"
CHUNK_OUT="${CHUNK_OUT:-$B/runs/A0__digits_mlp__r0}"
CHUNK_ROWS="${CHUNK_ROWS:-}"
GPU_LEASE="${D3A_GPU_LEASE:-/data1/zli538/r1_locks/gpu7.lock}"
CPU_LEASE="${D3A_CPU_LEASE:-/data1/zli538/r1_locks/cpus-64-79.lock}"
PYTHON="${D3A_PYTHON:-/data1/zli538/paperb_d3a_20261129/venv/bin/python}"
AUDIT_SHIM="${D3A_AUDIT_SHIM:-/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada}"
HARNESS="${D3A_HARNESS:-/data1/zli538/paperb_d3a_20261129/repo/harness}"
DATA_CACHE="${D3A_DATA_CACHE:-/data1/zli538/paperb_d3a_20261129/work/data_cache}"
PORT="${D3A_PORT:-8095}"
CPU_AFFINITY="${D3A_CPU_AFFINITY:-64-79}"
SYSTEM_PY="${D3A_SYSTEM_PYTHON:-python3}"
ENV_PIN="${D3A_ENV_PIN:-$R/environment_pin.py}"
MANIFEST="$R/manifest.json"
SCOPE="systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0"
STOP_RC=90
ENV_RC=89

cleanup() { [ -n "${SPID:-}" ] && kill -TERM "$SPID" 2>/dev/null || true; }
trap cleanup EXIT

mkdir -p "$V"
status() { echo "$(date -u +%FT%TZ) $*" | tee -a "$V/status.log"; }

# Seal the scene on an endpoint identity STOP.  Nothing is deleted; the capture directory and
# STOP.json stay for the infrastructure attempt record.
seal_scene() {
  local tag="$1" rc="$2" detail="$3"
  status "STOP endpoint_identity check=$tag rc=$rc scene=$V"
  # Quiesce the started server before hashing: its log must not change after the seal.
  if [ -n "${SPID:-}" ] && [ "${SPID}" != "0" ]; then
    kill -TERM "$SPID" 2>/dev/null || true
    wait "$SPID" 2>/dev/null || true
  fi
  sleep 1
  {
    echo "{"
    echo "  \"schema\": \"r1_d3_endpoint_stop/v1\","
    echo "  \"utc\": \"$(date -u +%FT%TZ)\","
    echo "  \"stage\": \"endpoint_identity\","
    echo "  \"check\": \"$tag\","
    echo "  \"rc\": $rc,"
    echo "  \"server_pid\": ${SPID:-0},"
    echo "  \"host\": \"127.0.0.1\","
    echo "  \"port\": $PORT,"
    echo "  \"manifest\": \"$MANIFEST\","
    echo "  \"observed\": \"$R/observed.json\","
    echo "  \"check_record\": \"$V/endpoint_check_${tag}.json\","
    echo "  \"detail\": \"$detail\""
    echo "}"
  } > "$V/STOP.json"
  ( cd "$V" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS ) 2>/dev/null \
    || ( cd "$V" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 shasum -a 256 > SHA256SUMS )
  exit "$STOP_RC"
}

# Fail closed on the signed rev6 direct environment before the card, the lease or the server.
verify_environment() {
  local rc
  status "environment_check_start python=$PYTHON shim=$AUDIT_SHIM"
  "$SYSTEM_PY" -B "$ENV_PIN" --manifest "$MANIFEST" --python "$PYTHON" --shim "$AUDIT_SHIM" \
    --out "$V/environment_check.json" >> "$V/environment_pin.log" 2>&1
  rc=$?
  if [ "$rc" != "0" ]; then
    status "STOP environment_pin rc=$rc record=$V/environment_check.json"
    exit "$ENV_RC"
  fi
  status "environment_check_pass"
}

# The one pre-chunk identity check.  It is called after readiness (so a foreign responder is
# caught before the probe result is trusted) and again immediately before every chunk.
verify_endpoint() {
  local tag="$1" out rc
  out="$V/endpoint_check_${tag}.json"
  status "endpoint_check_start tag=$tag pid=${SPID:-0} port=$PORT"
  "$PYTHON" -B -m r1.c3.d3.endpoint_guard \
    --manifest "$MANIFEST" --observed "$R/observed.json" \
    --server-pid "${SPID:-0}" --host 127.0.0.1 --port "$PORT" \
    --lease-path "$GPU_LEASE" --lease-fd 9 \
    --out "$out" >> "$V/guard.log" 2>&1
  rc=$?
  if [ "$rc" != "0" ]; then
    seal_scene "$tag" "$rc" "endpoint identity check failed; see endpoint_check_${tag}.json and guard.log"
  fi
  status "endpoint_check_pass tag=$tag"
}

# The signed manifest must carry the same CPU set this wrapper applies to the chunk.
MANIFEST_AFFINITY=$("$SYSTEM_PY" -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["route"]["cpu_affinity"])' "$MANIFEST" 2>/dev/null) \
  || { status "manifest route.cpu_affinity unreadable"; exit 80; }
[ "$MANIFEST_AFFINITY" = "$CPU_AFFINITY" ] || {
  status "STOP manifest cpu_affinity=$MANIFEST_AFFINITY but driver uses $CPU_AFFINITY"; exit 80;
}

# Bind the card from the canonical lease and the manifest, never from an inherited environment.
# a01 inherited an empty CUDA_VISIBLE_DEVICES, so llama-server silently used the CPU; a stale
# index would silently use a different card.  Both are refused here before any lease or server.
bind_gpu_lease() {
  local name index live uuid rc
  name=$(basename "$GPU_LEASE")
  index=$(printf '%s\n' "$name" | sed -n 's/^gpu\([0-9][0-9]*\)\.lock$/\1/p')
  uuid=$("$SYSTEM_PY" -B -c 'import json,sys; print(json.load(open(sys.argv[1]))["route"]["gpu_uuid"])' "$MANIFEST" 2>/dev/null)
  rc=$?
  if [ -z "$index" ]; then
    printf '{"schema":"r1_d3_gpu_binding/v1","utc":"%s","ok":false,"reason":"lease_name_has_no_card_index","lease":"%s"}\n' \
      "$(date -u +%FT%TZ)" "$GPU_LEASE" > "$V/gpu_binding.json"
    status "STOP gpu_binding reason=lease_index_unreadable lease=$GPU_LEASE"
    exit 87
  fi
  if [ "$rc" != "0" ] || [ -z "$uuid" ]; then
    printf '{"schema":"r1_d3_gpu_binding/v1","utc":"%s","ok":false,"reason":"manifest_gpu_uuid_unreadable","lease":"%s","index":%s}\n' \
      "$(date -u +%FT%TZ)" "$GPU_LEASE" "$index" > "$V/gpu_binding.json"
    status "STOP gpu_binding reason=manifest_uuid_unreadable manifest=$MANIFEST rc=$rc"
    exit 87
  fi
  live=$(nvidia-smi -i "$index" --query-gpu=uuid --format=csv,noheader,nounits 2>/dev/null \
    | head -1 | tr -d '[:space:]')
  if [ "$live" != "$uuid" ]; then
    printf '{"schema":"r1_d3_gpu_binding/v1","utc":"%s","ok":false,"reason":"uuid_mismatch","lease":"%s","index":%s,"manifest_uuid":"%s","live_uuid":"%s"}\n' \
      "$(date -u +%FT%TZ)" "$GPU_LEASE" "$index" "$uuid" "$live" > "$V/gpu_binding.json"
    status "STOP gpu_binding reason=uuid_mismatch lease=$GPU_LEASE index=$index live=$live manifest=$uuid"
    exit 87
  fi
  printf '{"schema":"r1_d3_gpu_binding/v1","utc":"%s","ok":true,"lease":"%s","index":%s,"manifest_uuid":"%s","live_uuid":"%s"}\n' \
    "$(date -u +%FT%TZ)" "$GPU_LEASE" "$index" "$uuid" "$live" > "$V/gpu_binding.json"
  export CUDA_VISIBLE_DEVICES="$index"
  status "gpu_binding index=$index uuid=$uuid lease=$GPU_LEASE"
}

bind_gpu_lease
verify_environment
if [ "${D3A_CHECK_ENV_ONLY:-0}" = "1" ]; then
  status "environment_only_run stop=before-lease"
  exit 0
fi

cd "$REPO"

# The reviewed screening cache must be staged for every OpenML node before a campaign.
for n in openml_breast_w openml_climate openml_credit_approval openml_ionosphere openml_sonar; do
  [ -d "$DATA_CACHE/$n/data_cache" ] || { status "data_cache missing for $n"; exit 81; }
done

# Canonical leases: fd 8 = CPUs 64-79, fd 9 = the GPU card the probe checks by inheritance.
exec 8>"$CPU_LEASE"
flock -n 8 || { echo "STOP: cpu lease busy" >&2; exit 75; }
exec 9>"$GPU_LEASE"
flock -n 9 || { echo "STOP: gpu lease busy" >&2; exit 76; }

export PATH="$(dirname "$PYTHON"):$PATH"
export PYTHONPATH="$AUDIT_SHIM"
export AR_HARNESS_ROOT="$HARNESS"

status "leases_taken gpu=$GPU_LEASE cpu=$CPU_LEASE wrapper=$$"
{
  echo "started_utc=$(date -u +%FT%TZ)"
  hostname
  nvidia-smi --query-gpu=index,uuid,name,driver_version,memory.total,memory.used,memory.free --format=csv,noheader
  nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader
} > "$V/lease_start.txt" 2>&1

# 1. Chunk-side probe, before the server is loaded.  fd 9 carries the GPU lease.
status "probe_start"
taskset -c "$CPU_AFFINITY" "$PYTHON" -B -m r1.c3.d3.probe \
  --launch "$CHUNK_LAUNCH" --manifest "$MANIFEST" \
  --out "$R/observed.json" --lease-path "$GPU_LEASE" \
  > "$V/probe_stdout.txt" 2> "$V/probe_stderr.txt"
PROBE_RC=$?
status "probe_rc=$PROBE_RC"
[ "$PROBE_RC" = "0" ] || exit 78

# 2. Frozen server under the same leases and CPU set.
mapfile -t SERVER_ARGV < <("$PYTHON" -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["route"]["server_argv"]))' "$MANIFEST")
[ "${#SERVER_ARGV[@]}" -gt 0 ] || { status "server_argv missing"; exit 80; }
printf "%q " "${SERVER_ARGV[@]}" > "$V/server_argv.txt"
echo >> "$V/server_argv.txt"
taskset -c "$CPU_AFFINITY" "${SERVER_ARGV[@]}" > "$V/server.log" 2>&1 &
SPID=$!
echo "$SPID" > "$V/server.pid"

READY=0
for _ in $(seq 1 240); do
  if curl -sf --max-time 1 http://127.0.0.1:"$PORT"/props > "$V/props.json" 2>/dev/null; then
    READY=1; break
  fi
  sleep 0.5
done
status "server_ready=$READY pid=$SPID"
[ "$READY" = "1" ] || seal_scene "server_ready" 77 "the started server did not answer /props"

# Readiness is not identity: a foreign responder can answer after a failed bind.
verify_endpoint "ready"

# 3. The reviewed chunk runner, same argv as both reviewed launchers.  Gated: default no campaign.
run_chunk_checked() {
  local launch="$1" out="$2" tag="$3" chunk_rc
  verify_endpoint "chunk_${tag}"
  status "chunk_start tag=$tag launch=$launch out=$out"
  $SCOPE taskset -c "$CPU_AFFINITY" "$PYTHON" -B -m r1.c3.d3.campaign_chunk \
    --launch "$launch" --out "$out" \
    --manifest "$MANIFEST" --observed "$R/observed.json" \
    > "$V/chunk_${tag}_stdout.txt" 2> "$V/chunk_${tag}_stderr.txt"
  chunk_rc=$?
  status "chunk_rc=$chunk_rc tag=$tag"
  [ "$chunk_rc" = "0" ] || exit 79
}

if [ "${RUN_CHUNK:-0}" = "1" ]; then
  if [ -n "$CHUNK_ROWS" ]; then
    [ -f "$CHUNK_ROWS" ] || { status "CHUNK_ROWS missing: $CHUNK_ROWS"; exit 82; }
    CHUNK_N=0
    while IFS=$'\t' read -r launch out; do
      [ -n "$launch" ] || continue
      CHUNK_N=$((CHUNK_N + 1))
      run_chunk_checked "$launch" "$out" "$(printf '%02d' "$CHUNK_N")"
    done < "$CHUNK_ROWS"
  else
    run_chunk_checked "$CHUNK_LAUNCH" "$CHUNK_OUT" "01"
  fi
else
  status "chunk_skipped RUN_CHUNK=$RUN_CHUNK"
fi

# 4. Close the server and release the canonical leases.
kill -TERM "$SPID" 2>/dev/null || true
wait "$SPID" 2>/dev/null || true
sleep 2
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader > "$V/compute_apps_after_stop.txt" 2>&1
nvidia-smi --query-gpu=index,uuid,name,driver_version,memory.total,memory.used,memory.free --format=csv,noheader > "$V/gpu_after_stop.txt" 2>&1
echo "ended_utc=$(date -u +%FT%TZ)" > "$V/lease_end.txt"
status "leases_released"
