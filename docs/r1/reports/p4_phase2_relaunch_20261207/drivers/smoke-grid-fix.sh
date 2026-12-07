#!/bin/bash
# compute/20261207-01 smoke: reproduce the grid fit path with CUDA_VISIBLE_DEVICES
# exported before the launcher process starts. Temporary roots outside out/.
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
ROOT=/data1/zli538/paperb_p4_phase2_20261206
LAUNCH=$ROOT/launch-4b79adc3
CALLER=$ROOT/paper
PRE=$ROOT/captures/final-20261206/final-preflight.json
HARNESS=/data1/zli538/paperb_p4_20261127/harness
ASSETS=$ROOT/assets
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY=$LAUNCH/r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py
SMOKE=$ROOT/smoke-gridfix-20261207
SINGLE=$SMOKE/single
CONC=$SMOKE/concurrent
RUN=$SMOKE/run
LOG=$RUN/smoke.log
STATUS=$RUN/smoke.status
FAIL=$RUN/smoke-failures.txt
mkdir -p "$RUN"
log(){ echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
fail(){ echo "FAIL $* $(date -u +%FT%TZ)" >> "$FAIL"; echo "STOP $* $(date -u +%FT%TZ)" > "$STATUS"; log "STOP $*"; exit 2; }

echo "START single+concurrent $(date -u +%FT%TZ)" > "$STATUS"
{
  echo "host=$(hostname) user=$(id -un) utc=$(date -u +%FT%TZ)"
  nvidia-smi --query-gpu=index,uuid,name,memory.total,memory.used,driver_version --format=csv,noheader
  echo "---"
  env | grep -E '^CUDA' || echo "no CUDA env inherited"
} > "$RUN/host-start.txt" 2>&1
log "smoke start root=$SMOKE"

build(){
  local outroot=$1 fold=$2 variant=$3 tag=$4
  log "build start $tag"
  "$PY" -IB "$ENTRY" build --caller "$CALLER" --preflight "$PRE" --output-root "$outroot" \
    --fold "$fold" --variant "$variant" --harness "$HARNESS" --assets "$ASSETS" \
    > "$RUN/build-$tag.json" 2> "$RUN/build-$tag.stderr" \
    || fail "build $tag rc=$?"
  log "build done $tag"
}

# The exact production-driver fit invocation, with the one added line in front.
fit(){
  local outroot=$1 gpu=$2 fold=$3 variant=$4 arm=$5 lr=$6 seed=$7 tag=$8
  export CUDA_VISIBLE_DEVICES="$gpu"
  log "fit start gpu=$gpu cuda_visible=$CUDA_VISIBLE_DEVICES $tag"
  "$PY" -IB "$ENTRY" fit --caller "$CALLER" --preflight "$PRE" --output-root "$outroot" \
    --fold "$fold" --variant "$variant" --arm "$arm" --lr "$lr" --seed "$seed" \
    --gpu "$gpu" --attempt 01 --harness "$HARNESS" --assets "$ASSETS" \
    > "$RUN/fit-$tag.json" 2> "$RUN/fit-$tag.stderr"
  local rc=$?
  if [ "$rc" -ne 0 ]; then
    echo "STOP fit gpu=$gpu $tag rc=$rc $(date -u +%FT%TZ)" >> "$FAIL"
    log "fit STOP gpu=$gpu $tag rc=$rc"
    return "$rc"
  fi
  log "fit done gpu=$gpu $tag"
  return 0
}

# 1) ONE fit cell end to end.
build "$SINGLE" node:digits_mlp pooled single-digits
fit "$SINGLE" 1 node:digits_mlp pooled kev-0.8b 1e-5 0 single-digits || fail "single digits fit"

# 2) TWO fit cells concurrently on different cards.
build "$CONC" node:openml_sonar pooled conc-sonar
build "$CONC" node:tabular_mlp pooled conc-tabular
( fit "$CONC" 2 node:openml_sonar pooled kev-0.8b 1e-5 0 conc-sonar; echo $? > "$RUN/conc-sonar.rc" ) &
P1=$!
( fit "$CONC" 3 node:tabular_mlp pooled kev-0.8b 1e-5 0 conc-tabular; echo $? > "$RUN/conc-tabular.rc" ) &
P2=$!
wait "$P1"; wait "$P2"
RC1=$(cat "$RUN/conc-sonar.rc" 2>/dev/null || echo missing)
RC2=$(cat "$RUN/conc-tabular.rc" 2>/dev/null || echo missing)
log "concurrent rcs sonar=$RC1 tabular=$RC2"
[ "$RC1" = 0 ] || fail "concurrent sonar rc=$RC1"
[ "$RC2" = 0 ] || fail "concurrent tabular rc=$RC2"

{
  echo "host=$(hostname) utc=$(date -u +%FT%TZ)"
  nvidia-smi --query-gpu=index,uuid,memory.used,utilization.gpu --format=csv,noheader
} > "$RUN/host-end.txt" 2>&1
echo "DONE smoke $(date -u +%FT%TZ)" > "$STATUS"
log "smoke done"
