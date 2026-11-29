#!/bin/bash
# compute/20261129-20 supplement: the success path with an explicitly empty inherited
# CUDA_VISIBLE_DEVICES (the a01 condition), plus a copy of the a01 scene evidence.
# ENGINEERING_ONLY; no campaign, chunk, audit, label or evaluation value.
set -uo pipefail
BASE=/data1/zli538/paperb_d3a_20261129/work/d3a_driverfix_20261129
REC="$BASE/record"
A01=/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129/driver_launch_20261129
V="$BASE/captures/success_empty_cvd"
mkdir -p "$V" "$BASE/captures/a01"
{
  echo "eng_id=d3a-eng-driverfix-20261129-b"
  echo "utc=$(date -u +%FT%TZ)"
  echo "host=$(hostname)"
  echo "user=$(id -un)"
  echo "driver_sha256=$(sha256sum "$REC/production_driver.sh" | cut -d' ' -f1)"
  echo "manifest_sha256=$(sha256sum "$REC/manifest.json" | cut -d' ' -f1)"
  echo "inherit_cuda_visible_devices=${CUDA_VISIBLE_DEVICES-<unset>}"
  nvidia-smi -i 7 --query-gpu=index,uuid,memory.used,memory.free,utilization.gpu --format=csv,noheader
  echo "card7_apps=$(nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader | grep -c 'GPU-3719bd35-06de-4674-7c7a-e56136fed589' || true)"
  echo "gpu7_lease_free=$(flock -n /data1/zli538/r1_locks/gpu7.lock -c true && echo yes || echo no)"
} > "$BASE/captures/supplement_preconditions.txt"

# Exactly the a01 inherited state: an empty, not merely unset, CUDA_VISIBLE_DEVICES.
export CUDA_VISIBLE_DEVICES=""
echo "exported_empty_cuda_visible_devices=${CUDA_VISIBLE_DEVICES-<unset>}" >> "$BASE/captures/supplement_preconditions.txt"

export D3A_B="$BASE"
export DRIVER_CAPTURE_DIR="$V"
export RUN_CHUNK=0
bash "$REC/production_driver.sh" > "$V/driver.log" 2>&1
rc=$?
echo "$rc" > "$V/DRIVER_EXIT"
cp -p "$REC/observed.json" "$V/observed_card7.json" 2>/dev/null || true
nvidia-smi --query-compute-apps=gpu_uuid,pid,used_memory --format=csv,noheader > "$V/compute_apps_after.txt" 2>&1
( cd "$V" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )

# a01 scene evidence, byte copies with their own seal.
for f in server.log launch.status STOP.json endpoint_check_ready.json driver.log status.log; do
  cp -p "$A01/$f" "$BASE/captures/a01/$f"
done
( cd "$BASE/captures/a01" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS )
echo "$(date -u +%FT%TZ) supplement_driver_rc=$rc capture=$V" | tee -a "$BASE/proof.status.log"
