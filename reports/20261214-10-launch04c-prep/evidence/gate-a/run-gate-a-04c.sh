#!/usr/bin/env bash
# Gate A for launch-04c: static walk + the driver's full value-free pre-lease sequence.
# Runs inside the standing TASL-2 worker tmux shell so own_pids=1184172 is an ancestor.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch04c
LC=$R/launch-04c
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-04c.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-04c: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$LC/harness" PYTHONPATH="$LC/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_04c.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-04c: driver value-free pre-lease sequence" | tee -a "$OUT"
AR_HARNESS_ROOT="$LC/harness" PYTHONPATH="$LC/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" gate_a_live_04c.py >> "$OUT" 2>&1
RC2=$?
echo "LIVE_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A done" | tee -a "$OUT"
echo $((RC1 + RC2)) > "$C/gate-a-04c.exit"
