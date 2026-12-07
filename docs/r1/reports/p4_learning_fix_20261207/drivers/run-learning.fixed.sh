#!/bin/bash
# P.4 phase-2 learning-curve driver, fixed for compute/20261207-04.
# The only functional changes from the launch-record driver (sha256
# 9cfd004106aa389c2d6e8aff05528cca44e302607d7b6f4a2d4ca79cb068debb) are the
# two pre-run checks: the learning stage reads the full-fold selection at
# out/<run>/full/selection.json (the file select writes and fit --rows reads),
# not full/<variant>/selection.json (never written), and it fails closed on an
# incomplete selection before any fit starts.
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
LOG=$RUN/learning.log
STATUS=$RUN/learning.status
FAIL=$RUN/learning-failures.txt
GLOBAL_STOP=$RUN/LEARNING_GLOBAL_STOP
mkdir -p "$RUN/learning"
log(){ echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
stop(){ echo "STOP $* $(date -u +%FT%TZ)" >> "$FAIL"; echo "STOP $* $(date -u +%FT%TZ)" > "$STATUS"; touch "$GLOBAL_STOP"; log "GLOBAL STOP $*"; exit 2; }
rm -f "$GLOBAL_STOP"
echo "START $(date -u +%FT%TZ)" > "$STATUS"
log "learning driver start caller=$CALLER launch=$LAUNCH"
SEL=$OUT/trackp-p4-p2-a5-20261206-a/full/selection.json
[ -f "$SEL" ] || stop "missing selection full"
"$PY" -B "$RUN/check_learning_selection.py" "$SEL" > "$RUN/learning-selection-check.json" 2> "$RUN/learning-selection-check.stderr" \
  || stop "learning selection check rc=$?"
log "selection check $(tr -d '\n' < "$RUN/learning-selection-check.json")"
"$PY" -B "$RUN/gen_learning.py" > "$RUN/learning-jobs.json" 2> "$RUN/learning-jobs.stderr" \
  || stop "gen_learning rc=$?"
log "jobs $(cat "$RUN/learning-jobs.json")"
PENDING=$("$PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["pending"])' "$RUN/learning-jobs.json")
if [ "$PENDING" -eq 0 ]; then
  log "no pending learning fits"
else
  worker(){
    GPU=$1; LIST=$2
    while IFS=$'\t' read -r VAR ARM RATE SEED ROWS; do
      [ -e "$GLOBAL_STOP" ] && return 3
      TAG="${VAR}_${ARM}_${RATE}_s${SEED}_n${ROWS}"
      log "fit start gpu=$GPU $TAG"
      # compute/20261207-01: bind the card before this process imports torch/CUDA.
      export CUDA_VISIBLE_DEVICES="$GPU"
      "$PY" -IB "$ENTRY" fit --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" \
        --fold full --variant "$VAR" --arm "$ARM" --lr "$RATE" --seed "$SEED" --rows "$ROWS" \
        --gpu "$GPU" --attempt 01 --harness "$HARNESS" --assets "$ASSETS" \
        > "$RUN/learning/$TAG.json" 2> "$RUN/learning/$TAG.stderr"
      RC=$?
      if [ "$RC" -ne 0 ]; then
        echo "STOP fit gpu=$GPU $TAG rc=$RC $(date -u +%FT%TZ)" >> "$FAIL"
        touch "$GLOBAL_STOP"
        log "fit STOP gpu=$GPU $TAG rc=$RC"
        return "$RC"
      fi
      echo "OK gpu=$GPU $TAG $(date -u +%FT%TZ)" >> "$RUN/learning-done.txt"
      log "fit done gpu=$GPU $TAG"
    done < "$LIST"
  }
  PIDS=()
  for i in 0 1 2 3 4 5 6 7; do
    worker "$i" "$RUN/learning-jobs.$i" &
    PIDS+=($!)
  done
  for p in "${PIDS[@]}"; do
    wait "$p"; RC=$?
    if [ "$RC" -ne 0 ]; then touch "$GLOBAL_STOP"; fi
  done
  if [ -e "$GLOBAL_STOP" ]; then stop "one or more learning fits stopped"; fi
fi
echo "DONE learning $(date -u +%FT%TZ)" > "$STATUS"
log "learning driver done"
