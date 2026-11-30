#!/bin/bash
# Launcher for the E-INT bounded cap check (compute/20261130-01,
# R1-PAPERC-EINT-CAP-CHECK, main 287204154).
#
#   eint_cap_check_run.sh phase1 <paper> <data> <outroot> <gpu-index> <gpu-uuid> <python> <brief> <binding-receipt>
#   eint_cap_check_run.sh phase2 <paper> <data> <outroot> <gpu-index> <gpu-uuid> <python> <brief> <binding-receipt> <cap-bytes>
#
# One fresh Python process per attempt, one canonical per-card lease for the phase,
# a sampled device-process record and a SHA256SUMS seal in every attempt directory.
# A CUDA OOM (rc 3) is a feasibility outcome, recorded and not an infrastructure STOP.
set -uo pipefail
PHASE=${1:-}; PAPER=${2:-}; DATA=${3:-}; OUTROOT=${4:-}; GPU_INDEX=${5:-}; GPU_UUID=${6:-}
PYTHON=${7:-}; BRIEF=${8:-}; BINDING=${9:-}; CAP=${10:-}
case "$PHASE" in phase1|phase2) ;; *) echo "usage: $0 phase1|phase2 ..." >&2; exit 2 ;; esac
[ -n "$PAPER" ] && [ -n "$DATA" ] && [ -n "$OUTROOT" ] && [ -n "$GPU_INDEX" ] && [ -n "$GPU_UUID" ] && [ -n "$PYTHON" ] || {
  echo "STOP: missing argument" >&2; exit 2; }
[ -n "$BRIEF" ] && [ -f "$BRIEF" ] || { echo "STOP: the reviewed design brief is required" >&2; exit 2; }
[ -n "$BINDING" ] && [ -f "$BINDING" ] || { echo "STOP: the rendered staging receipt is required" >&2; exit 2; }
[ -x "$PYTHON" ] || { echo "STOP: interpreter is not executable: $PYTHON" >&2; exit 2; }
if [ "$PHASE" = phase2 ]; then
  [ -n "$CAP" ] || { echo "STOP: phase2 needs the confirmed cap in bytes" >&2; exit 2; }
fi
HERE=$(cd "$(dirname "$0")" && pwd)
DRIVER="$HERE/eint_cap_check.py"
[ -f "$DRIVER" ] || { echo "STOP: driver is absent" >&2; exit 2; }
mkdir -p "$OUTROOT" || exit 2
cp "$0" "$OUTROOT/eint_cap_check_run.sh" || exit 2
cp "$DRIVER" "$OUTROOT/eint_cap_check.py" || exit 2
cp "$BRIEF" "$OUTROOT/BRIEF.md" || exit 2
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
if [ "$PHASE" = phase2 ]; then
  [ $((CAP / 1048576)) -le "$TOTAL_MIB" ] || { echo "STOP: the cap exceeds the card memory" >&2; exit 2; }
fi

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
  local tag=$1 context=$2 packed=$3 seed=$4 dir="$OUTROOT/$1" pid sampler rc
  mkdir "$dir" || return 6
  empty_card "$tag" "$dir" || return 2
  "$PYTHON" -m pip freeze > "$dir/env-freeze.txt" 2> "$dir/env-freeze-errors.txt" || return 6
  CUDA_VISIBLE_DEVICES="$GPU_UUID" PYTHONPATH="$PAPER:$PAPER/paperC/src" EINT_LEASE_JSON="$OUTROOT/lease.json" \
    "$PYTHON" -B "$DRIVER" --paper "$PAPER" --data "$DATA" --out "$dir" --context "$context" \
    --packed "$packed" --seed "$seed" --cap-bytes "$CAP" --gpu-uuid "$GPU_UUID" --kind capcheck \
    --tag "$tag" --brief "$BRIEF" --binding-receipt "$BINDING" > "$dir/stdout.txt" 2> "$dir/stderr.txt" &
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

if [ "$PHASE" = phase1 ]; then
  # 2176 and 2208 MiB; B alone and A+B twice each at seed 61005.
  cases=""
  for capmib in ${EINT_CAP_LIST:-2176 2208}; do
    cap=$((capmib * 1048576))
    for packed in 0 1; do
      layout=$([ "$packed" = 0 ] && echo B || echo A+B)
      for rep in 1 2; do
        cases="$cases ${capmib}:1536:${packed}:61005:cap${capmib}-${layout}-r${rep}"
      done
    done
  done
else
  cases=""
  for seed in 61006 61007; do
    for cell in baseline:512:0 A:512:1 B:1536:0 A+B:1536:1; do
      name=${cell%%:*}; rest=${cell#*:}; context=${rest%%:*}; packed=${rest#*:}
      cases="$cases ${capmib:-0}:${context}:${packed}:${seed}:${name}-s${seed}"
    done
  done
fi

FAILED=0
: > "$OUTROOT/cases-complete.txt"
: > "$OUTROOT/oom-cases.txt"
for item in $cases; do
  IFS=: read -r capmib context packed seed tag <<< "$item"
  if [ "$PHASE" = phase1 ]; then
    CAP=$((capmib * 1048576))
  fi
  run_one "$tag" "$context" "$packed" "$seed"
  rc=$?
  if [ "$rc" -eq 0 ]; then
    printf '%s\n' "$tag" >> "$OUTROOT/cases-complete.txt"
    continue
  fi
  if [ "$rc" -eq 3 ] && [ -f "$OUTROOT/$tag/result.json" ]; then
    printf '%s\n' "$tag" >> "$OUTROOT/cases-complete.txt"
    printf '%s\n' "$tag" >> "$OUTROOT/oom-cases.txt"
    continue
  fi
  printf '%s rc=%s\n' "$tag" "$rc" > "$OUTROOT/MEASUREMENT_STOP.txt"
  FAILED=1
  break
done
date -u +%FT%TZ > "$OUTROOT/lease-released-utc.txt" || { echo "STOP: lease release record failed" >&2; exit 5; }
if [ "$FAILED" -eq 0 ]; then
  printf '%s phase complete; attempts=%s oom=%s\n' "$PHASE" "$(wc -l < "$OUTROOT/cases-complete.txt")" "$(wc -l < "$OUTROOT/oom-cases.txt")" > "$OUTROOT/PHASE_COMPLETE.txt"
fi
(cd "$OUTROOT" && find . -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS) \
  || { echo "STOP: top-level seal failed" >&2; exit 5; }
exit "$FAILED"
