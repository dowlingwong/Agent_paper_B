#!/bin/bash
set -uo pipefail
export PATH="$HOME/.local/bin:$PATH"
ROOT=/data1/zli538/paperb_p4_phase2_20261206
LAUNCH=$ROOT/launch-4b79adc3
CALLER=$ROOT/paper
PRE=$ROOT/captures/final-20261206/final-preflight.json
HARNESS=/data1/zli538/paperb_p4_20261127/harness
ASSETS=$ROOT/assets
OUT=$ROOT/out
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
ENTRY=$LAUNCH/r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py
RUN=$ROOT/run
LOG=$RUN/grid.log
STATUS=$RUN/grid.status
FAIL=$RUN/fit-failures.txt
GLOBAL_STOP=$RUN/GLOBAL_STOP
mkdir -p "$RUN/fits"
log(){ echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
stop(){ echo "STOP $* $(date -u +%FT%TZ)" >> "$FAIL"; echo "STOP $* $(date -u +%FT%TZ)" > "$STATUS"; touch "$GLOBAL_STOP"; log "GLOBAL STOP $*"; exit 2; }
rm -f "$GLOBAL_STOP"
echo "START $(date -u +%FT%TZ)" > "$STATUS"
log "grid driver start caller=$CALLER launch=$LAUNCH"

# One authorize confirms the published note and signed checkout before any paid work.
"$PY" -IB "$ENTRY" authorize --caller "$CALLER" --preflight "$PRE" > "$RUN/authorize-grid.json" 2> "$RUN/authorize-grid.stderr" \
  || stop "authorize rc=$?"

FOLDS=(full node:digits_mlp node:openml_breast_w node:openml_climate node:openml_credit_approval node:openml_ionosphere node:openml_sonar node:tabular_mlp suite:MLAgentBench suite:MLGym)
VARIANTS=(pooled sweep2_only)

for FOLD in "${FOLDS[@]}"; do
  for VAR in "${VARIANTS[@]}"; do
    FDIR=$OUT/trackp-p4-p2-a5-20261206-a/$(echo "$FOLD" | tr ':' '-')/$VAR
    if [ -f "$FDIR/build-receipt.json" ]; then log "build exists $FOLD $VAR"; continue; fi
    log "build start $FOLD $VAR"
    "$PY" -IB "$ENTRY" build --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" \
      --fold "$FOLD" --variant "$VAR" --harness "$HARNESS" --assets "$ASSETS" \
      > "$RUN/build-$(echo "$FOLD" | tr ':' '-')-$VAR.json" 2> "$RUN/build-$(echo "$FOLD" | tr ':' '-')-$VAR.stderr" \
      || stop "build $FOLD $VAR rc=$?"
    log "build done $FOLD $VAR"
  done
done

"$PY" -B "$RUN/gen_jobs.py" > "$RUN/jobs.json" 2> "$RUN/jobs.stderr" || stop "gen_jobs rc=$?"
log "jobs $(cat "$RUN/jobs.json")"
PENDING=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["pending"])' "$RUN/jobs.json")
if [ "$PENDING" -eq 0 ]; then
  log "no pending fits"
else
  worker(){
    GPU=$1; LIST=$2
    while IFS=$'\t' read -r FOLD VAR ARM RATE SEED; do
      [ -e "$GLOBAL_STOP" ] && return 3
      TAG="$(echo "$FOLD" | tr ':' '-')_${VAR}_${ARM}_${RATE}_s${SEED}"
      # compute/20261207-01: a relaunch after a reviewed infrastructure STOP uses a new
      # attempt id for a cell whose attempt-01 exists without complete.json; a cell that
      # was never attempted keeps attempt-01. Nothing is ever resumed in place.
      CELL=$OUT/trackp-p4-p2-a5-20261206-a/$(echo "$FOLD" | tr ':' '-')/$VAR/${ARM}-lr${RATE}-s${SEED}
      ATTEMPT=01
      if [ -d "$CELL/attempt-01" ] && [ ! -f "$CELL/attempt-01/complete.json" ]; then ATTEMPT=02; fi
      log "fit start gpu=$GPU attempt=$ATTEMPT $TAG"
      # compute/20261207-01: bind the card before this process imports torch/CUDA.
      export CUDA_VISIBLE_DEVICES="$GPU"
      "$PY" -IB "$ENTRY" fit --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" \
        --fold "$FOLD" --variant "$VAR" --arm "$ARM" --lr "$RATE" --seed "$SEED" \
        --gpu "$GPU" --attempt "$ATTEMPT" --harness "$HARNESS" --assets "$ASSETS" \
        > "$RUN/fits/$TAG.json" 2> "$RUN/fits/$TAG.stderr"
      RC=$?
      if [ "$RC" -ne 0 ]; then
        echo "STOP fit gpu=$GPU $TAG rc=$RC $(date -u +%FT%TZ)" >> "$FAIL"
        touch "$GLOBAL_STOP"
        log "fit STOP gpu=$GPU $TAG rc=$RC"
        return "$RC"
      fi
      echo "OK gpu=$GPU $TAG $(date -u +%FT%TZ)" >> "$RUN/fit-done.txt"
      log "fit done gpu=$GPU $TAG"
    done < "$LIST"
  }
  PIDS=()
  for i in 0 1 2 3 4 5 6 7; do
    worker "$i" "$RUN/jobs.$i" &
    PIDS+=($!)
  done
  for p in "${PIDS[@]}"; do
    wait "$p"; RC=$?
    if [ "$RC" -ne 0 ]; then touch "$GLOBAL_STOP"; fi
  done
  if [ -e "$GLOBAL_STOP" ]; then stop "one or more fits stopped"; fi
fi

for FOLD in "${FOLDS[@]}"; do
  FDIR=$OUT/trackp-p4-p2-a5-20261206-a/$(echo "$FOLD" | tr ':' '-')
  if [ -f "$FDIR/selection.json" ]; then log "selection exists $FOLD"; else
    log "select start $FOLD"
    "$PY" -IB "$ENTRY" select --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" --fold "$FOLD" \
      > "$RUN/select-$(echo "$FOLD" | tr ':' '-').json" 2> "$RUN/select-$(echo "$FOLD" | tr ':' '-').stderr" \
      || stop "select $FOLD rc=$?"
    log "select done $FOLD"
  fi
  if [ "$FOLD" = full ]; then ARMS=(kev-0.8b kev-4b qwen3.5-0.8b-base qwen3.5-4b-base); else ARMS=(kev-0.8b kev-4b); fi
  for ARM in "${ARMS[@]}"; do
    TDIR=$FDIR/*/"$ARM"-*
    if ls $FDIR/*/selection.json >/dev/null 2>&1; then :; fi
    log "calibrate start $FOLD $ARM"
    "$PY" -IB "$ENTRY" calibrate --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" --fold "$FOLD" --arm "$ARM" \
      > "$RUN/calibrate-$(echo "$FOLD" | tr ':' '-')-$ARM.json" 2> "$RUN/calibrate-$(echo "$FOLD" | tr ':' '-')-$ARM.stderr" \
      || stop "calibrate $FOLD $ARM rc=$?"
    log "calibrate done $FOLD $ARM"
  done
done

echo "DONE grid+select+calibrate $(date -u +%FT%TZ)" > "$STATUS"
log "grid driver done"
