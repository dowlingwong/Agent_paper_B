#!/bin/bash
# compute/20261129-20 item 2: attempt a02 launcher (same signed note and paper commit,
# reviewed driver).  a01 stays sealed at driver_launch_20261129.  This attempt consumes the
# production run id; a01 did not.
set -uo pipefail
PB=/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129
V=$PB/driver_launch_a02_20261129
mkdir -p "$V"
{
  echo "attempt=a02"
  echo "started_utc=$(date -u +%FT%TZ)"
  echo "host=$(hostname)"
  echo "tmux_session=${TMUX_SESSION_NAME:-unknown}"
  echo "wrapper_pid=$$"
  echo "checkout=$(cd "$PB/repo" && git rev-parse HEAD)"
  echo "manifest_sha256=$(sha256sum "$PB/record/manifest.json" | cut -d' ' -f1)"
  echo "driver_sha256=$(sha256sum "$PB/record/production_driver.sh" | cut -d' ' -f1)"
  echo "note_sha256=$(sha256sum "$PB/repo/docs/r1/authorizations/d3a_20261129.md" | cut -d' ' -f1)"
  echo "chunks=$(wc -l < "$PB/record/chunks.tsv")"
  echo "production_run_id=d3a-prod-20261128-a"
  echo "inherit_cuda_visible_devices=${CUDA_VISIBLE_DEVICES:-unset}"
} > "$V/launch.status"
cd "$PB" || exit 1
export D3A_B="$PB"
export DRIVER_CAPTURE_DIR="$V"
export RUN_CHUNK=1
export CHUNK_ROWS="$PB/record/chunks.tsv"
bash "$PB/record/production_driver.sh" >> "$V/driver.log" 2>&1
rc=$?
{
  echo "ended_utc=$(date -u +%FT%TZ)"
  echo "driver_rc=$rc"
} >> "$V/launch.status"
echo "$rc" > "$V/DRIVER_EXIT"
exit "$rc"
