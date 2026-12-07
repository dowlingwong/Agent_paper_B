#!/bin/bash
set -uo pipefail
ROOT=/data1/zli538/paperb_p4_phase2_20261206
RUN=$ROOT/run
echo "START all $(date -u +%FT%TZ)" > "$RUN/all.status"
bash "$ROOT/run-grid.sh"
RC1=$?
if [ "$RC1" -ne 0 ]; then
  echo "STOP grid rc=$RC1 $(date -u +%FT%TZ)" > "$RUN/all.status"
  exit "$RC1"
fi
bash "$ROOT/run-learning.sh"
RC2=$?
if [ "$RC2" -ne 0 ]; then
  echo "STOP learning rc=$RC2 $(date -u +%FT%TZ)" > "$RUN/all.status"
  exit "$RC2"
fi
echo "DONE grid+learning $(date -u +%FT%TZ)" > "$RUN/all.status"
