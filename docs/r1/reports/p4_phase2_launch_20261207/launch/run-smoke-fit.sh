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
STATUS=$RUN/smoke-fit.status
mkdir -p "$RUN"
echo "START $(date -u +%FT%TZ)" > "$STATUS"
"$PY" -IB "$ENTRY" fit --caller "$CALLER" --preflight "$PRE" --output-root "$OUT" \
  --fold full --variant pooled --arm kev-0.8b --lr 1e-5 --seed 0 \
  --gpu 0 --attempt 01 --harness "$HARNESS" --assets "$ASSETS" \
  > "$RUN/smoke-fit.json" 2> "$RUN/smoke-fit.stderr"
rc=$?
echo "EXIT=$rc $(date -u +%FT%TZ)" >> "$STATUS"
exit $rc
