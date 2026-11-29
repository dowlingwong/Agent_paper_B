#!/bin/bash
# Reviewed launcher for the E-INT short shape measurements (compute/20261129-19).
# One fresh Python process per shape, one canonical per-card lease for the whole sweep,
# a sampled device-process record and a SHA256SUMS seal in every attempt directory.
#
#   eint_shape_run.sh sweep   <paper> <data> <outroot> <gpu-index> <gpu-uuid> <cap-bytes> <python> <brief> <binding-receipt>
#   eint_shape_run.sh confirm <paper> <data> <outroot> <gpu-index> <gpu-uuid> <cap-bytes> <python> <b-context> <brief> <binding-receipt>
set -uo pipefail
KIND=${1:-}; PAPER=${2:-}; DATA=${3:-}; OUTROOT=${4:-}; GPU_INDEX=${5:-}; GPU_UUID=${6:-}
CAP=${7:-}; PYTHON=${8:-}
if [ "$KIND" = sweep ]; then BRIEF=${9:-}; BINDING=${10:-}; B_CONTEXT=; else B_CONTEXT=${9:-}; BRIEF=${10:-}; BINDING=${11:-}; fi
case "$KIND" in sweep|confirm) ;; *) echo "usage: $0 sweep <paper> <data> <outroot> <gpu-index> <gpu-uuid> <cap-bytes> <python> <brief> <binding-receipt> | confirm ... <b-context> <brief> <binding-receipt>" >&2; exit 2 ;; esac
[ -n "$PAPER" ] && [ -n "$DATA" ] && [ -n "$OUTROOT" ] && [ -n "$GPU_INDEX" ] && [ -n "$GPU_UUID" ] && [ -n "$CAP" ] && [ -n "$PYTHON" ] || {
  echo "STOP: missing argument" >&2; exit 2; }
[ "$KIND" = confirm ] && { [ -n "$B_CONTEXT" ] || { echo "STOP: confirm needs the selected context" >&2; exit 2; }; }
[ -n "$BRIEF" ] && [ -f "$BRIEF" ] || { echo "STOP: the reviewed design brief is required" >&2; exit 2; }
[ -n "$BINDING" ] && [ -f "$BINDING" ] || { echo "STOP: the rendered staging receipt is required" >&2; exit 2; }
[ -x "$PYTHON" ] || { echo "STOP: interpreter is not executable: $PYTHON" >&2; exit 2; }
[ "$KIND" = sweep ] && [ "$CAP" = 19327352832 ] || [ "$KIND" = confirm ] || { echo "STOP: the sweep uses the 18 GiB allocator setting" >&2; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd)
DRIVER="$HERE/eint_shape_probe.py"
[ -f "$DRIVER" ] || { echo "STOP: driver is absent" >&2; exit 2; }
mkdir -p "$OUTROOT" || exit 2
cp "$0" "$OUTROOT/eint_shape_run.sh" || exit 2
LOCK_ROOT=${EINT_LOCK_ROOT:-/data1/zli538/r1_locks}
mkdir -p "$LOCK_ROOT" || exit 2
LOCK="$LOCK_ROOT/gpu${GPU_INDEX}.lock"
exec 9>"$LOCK"
flock -n 9 || { echo "STOP: the canonical GPU lease is held: $LOCK" >&2; exit 2; }
{
  echo "{\"lock\":\"$LOCK\",\"gpu_index\":$GPU_INDEX,\"gpu_uuid\":\"$GPU_UUID\",\"host\":\"$(hostname)\",\"acquired_utc\":\"$(date -u +%FT%TZ)\"}"
} > "$OUTROOT/lease.json"
nvidia-smi -i "$GPU_UUID" --query-gpu=uuid,name,driver_version,memory.total --format=csv,noheader \
  > "$OUTROOT/gpu.txt" 2>&1 || { echo "STOP: the leased UUID is not visible" >&2; exit 2; }
grep -q "$GPU_UUID" "$OUTROOT/gpu.txt" || { echo "STOP: nvidia-smi does not report the leased UUID" >&2; exit 2; }
INDEX_UUID=$(nvidia-smi -i "$GPU_INDEX" --query-gpu=uuid --format=csv,noheader | tr -d ' ')
[ "$INDEX_UUID" = "$GPU_UUID" ] || { echo "STOP: index $GPU_INDEX is $INDEX_UUID, not $GPU_UUID" >&2; exit 2; }
TOTAL_MIB=$(nvidia-smi -i "$GPU_UUID" --query-gpu=memory.total --format=csv,noheader,nounits | tr -d ' ')
[ $((CAP / 1048576)) -le "$TOTAL_MIB" ] || { echo "STOP: the cap exceeds the card memory" >&2; exit 2; }

empty_card() {
  local tag=$1 dir=$2
  nvidia-smi -i "$GPU_UUID" --query-compute-apps=pid,used_memory --format=csv,noheader,nounits \
    > "$dir/foreign-before.txt" 2> "$dir/foreign-before-errors.txt"
  if [ -s "$dir/foreign-before.txt" ]; then
    echo "STOP: card is not empty before $tag" >&2
    cat "$dir/foreign-before.txt" >&2
    return 2
  fi
}

run_one() {
  local tag=$1 context=$2 packed=$3 repeat=$4 dir="$OUTROOT/$1" pid sampler rc
  local -a extra=(--brief "$BRIEF" --binding-receipt "$BINDING")
  mkdir "$dir" || return 6
  empty_card "$tag" "$dir" || return 2
  "$PYTHON" -m pip freeze > "$dir/env-freeze.txt" 2> "$dir/env-freeze-errors.txt" || return 6
  CUDA_VISIBLE_DEVICES="$GPU_UUID" PYTHONPATH="$PAPER:$PAPER/paperC/src" EINT_LEASE_JSON="$OUTROOT/lease.json" \
    "$PYTHON" -B "$DRIVER" --paper "$PAPER" --data "$DATA" --out "$dir" --context "$context" \
    --packed "$packed" --cap-bytes "$CAP" --gpu-uuid "$GPU_UUID" --kind "$KIND" --tag "$tag" --repeat "$repeat" \
    "${extra[@]}" > "$dir/stdout.txt" 2> "$dir/stderr.txt" &
  pid=$!
  printf '%s\n' "$pid" > "$dir/runner-pid.txt"
  (
    while kill -0 "$pid" 2>/dev/null; do
      printf '%s\n' "$(date -u +%FT%TZ)" >> "$dir/process-memory.txt"
      nvidia-smi -i "$GPU_UUID" --query-compute-apps=pid,used_memory --format=csv,noheader,nounits \
        2>> "$dir/process-memory-errors.txt" \
        | awk -F, -v pid="$pid" '{ gsub(/ /, "", $1); print ($1 == pid ? "runner" : "other") "," $2 }' \
        >> "$dir/process-memory.txt" || true
      printf '%s %s\n' "$(date -u +%FT%TZ)" \
        "$(nvidia-smi -i "$GPU_UUID" --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | tr -d ' ')" \
        >> "$dir/device-memory.txt" || true
      sleep 1
    done
  ) &
  sampler=$!
  wait "$pid"; rc=$?
  wait "$sampler" 2>/dev/null || true
  printf '%s\n' "$rc" > "$dir/exit-code.txt" || { echo "STOP: exit record failed" >&2; return 5; }
  date -u +%FT%TZ > "$dir/finished-utc.txt" || { echo "STOP: finish record failed" >&2; return 5; }
  nvidia-smi -i "$GPU_UUID" --query-compute-apps=pid,used_memory --format=csv,noheader,nounits \
    > "$dir/after.txt" 2> "$dir/after-errors.txt" || true
  (cd "$dir" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS) \
    || { echo "STOP: attempt seal failed in $dir" >&2; return 5; }
  return "$rc"
}

if [ "$KIND" = sweep ]; then
  cases="512:0:1:shape-c512-p0-r1 512:0:2:shape-c512-p0-r2 512:1:1:shape-c512-p1-r1 512:1:2:shape-c512-p1-r2 \
1024:0:1:shape-c1024-p0-r1 1024:0:2:shape-c1024-p0-r2 1024:1:1:shape-c1024-p1-r1 1024:1:2:shape-c1024-p1-r2 \
1536:0:1:shape-c1536-p0-r1 1536:0:2:shape-c1536-p0-r2 1536:1:1:shape-c1536-p1-r1 1536:1:2:shape-c1536-p1-r2 \
2048:0:1:shape-c2048-p0-r1 2048:0:2:shape-c2048-p0-r2 2048:1:1:shape-c2048-p1-r1 2048:1:2:shape-c2048-p1-r2"
else
  cases="512:0:0:confirm-baseline 512:1:0:confirm-A $B_CONTEXT:0:0:confirm-B $B_CONTEXT:1:0:confirm-A+B"
fi
FAILED=0
: > "$OUTROOT/cases-complete.txt"
: > "$OUTROOT/oom-cases.txt"
for item in $cases; do
  IFS=: read -r context packed repeat tag <<< "$item"
  run_one "$tag" "$context" "$packed" "$repeat"
  rc=$?
  if [ "$rc" -eq 0 ]; then
    printf '%s\n' "$tag" >> "$OUTROOT/cases-complete.txt"
    continue
  fi
  # In confirm mode a probe OOM (rc 3) is an expected feasibility outcome, not an
  # infrastructure loss: record it and still run the remaining cells, including A+B.
  if [ "$KIND" = confirm ] && [ "$rc" -eq 3 ] && [ -f "$OUTROOT/$tag/result.json" ]; then
    printf '%s\n' "$tag" >> "$OUTROOT/cases-complete.txt"
    printf '%s\n' "$tag" >> "$OUTROOT/oom-cases.txt"
    continue
  fi
  printf '%s rc=%s\n' "$tag" "$rc" > "$OUTROOT/MEASUREMENT_STOP.txt"
  FAILED=1
  break
done
date -u +%FT%TZ > "$OUTROOT/lease-released-utc.txt" || { echo "STOP: lease release record failed" >&2; exit 5; }
if [ "$KIND" = confirm ] && [ "$FAILED" -eq 0 ]; then
  printf 'four confirmations attempted; oom=%s\n' "$(wc -l < "$OUTROOT/oom-cases.txt")" > "$OUTROOT/CONFIRMATION_COMPLETE.txt"
fi
(cd "$OUTROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS) \
  || { echo "STOP: top-level seal failed" >&2; exit 5; }
exit "$FAILED"
