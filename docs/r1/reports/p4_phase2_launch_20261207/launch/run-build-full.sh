#!/bin/bash
export PATH="$HOME/.local/bin:$PATH"
set -uo pipefail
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
STATUS=$RUN/build-full.status
mkdir -p "$RUN"
echo "START $(date -u +%FT%TZ)" > "$STATUS"
for VAR in pooled sweep2_only; do
  echo "BUILD $VAR start $(date -u +%FT%TZ)"
  "$PY" -IB "$ENTRY" build --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" \
    --fold full --variant "$VAR" --harness "$HARNESS" --assets "$ASSETS" \
    > "$RUN/build-full-$VAR.json" 2> "$RUN/build-full-$VAR.stderr"
  rc=$?
  echo "BUILD $VAR rc=$rc end $(date -u +%FT%TZ)"
  if [ $rc -ne 0 ]; then
    echo "STOP build $VAR rc=$rc $(date -u +%FT%TZ)" > "$STATUS"
    cat "$RUN/build-full-$VAR.stderr" >&2
    exit $rc
  fi
done
echo "DONE build full both variants $(date -u +%FT%TZ)" > "$STATUS"
