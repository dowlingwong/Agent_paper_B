#!/bin/bash
set -u
ROOT=/ceph/dwong/pbc-20261216-16-a4
RUN_NAME="${1:-pbc-20261216-16-repro-r2}"
OUT="$ROOT/repro/$RUN_NAME"
if [ -e "$OUT" ]; then echo "STOP: repro output exists: $OUT"; exit 3; fi
mkdir -p "$ROOT/repro"
mkdir -m 700 "$OUT"
STATUS="$OUT/STATUS"
echo "started_utc=$(date -u +%FT%TZ) run=$RUN_NAME" > "$STATUS"
# Frozen worker mode: PINNED launch-wrapper environment (frozen venv first on PATH, no PYTHONPATH).
echo "=== frozen mode ==="
env -i HOME="$HOME" USER="$USER" LOGNAME="$LOGNAME" SHELL="$SHELL" \
  PATH="/ceph/dwong/r1_prepare_20261025/venv/bin:/usr/local/bin:/usr/bin:/bin" \
  AR_HARNESS_ROOT="$ROOT/harness" PYTHONDONTWRITEBYTECODE=1 \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/repro_check.py" --mode frozen --out "$OUT/frozen" \
  > "$OUT/frozen.log" 2> "$OUT/frozen.err"
RC_FROZEN=$?
echo "frozen_rc=$RC_FROZEN" >> "$STATUS"
# Old packet worker mode: old packet anaconda python3 first on PATH.
echo "=== old mode ==="
env -i HOME="$HOME" USER="$USER" LOGNAME="$LOGNAME" SHELL="$SHELL" \
  PATH="/home/dwong/anaconda3/bin:/usr/local/bin:/usr/bin:/bin" \
  AR_HARNESS_ROOT="$ROOT/harness" PYTHONDONTWRITEBYTECODE=1 \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/repro_check.py" --mode old --out "$OUT/old" \
  > "$OUT/old.log" 2> "$OUT/old.err"
RC_OLD=$?
echo "old_rc=$RC_OLD" >> "$STATUS"
echo "ended_utc=$(date -u +%FT%TZ)" >> "$STATUS"
echo "done frozen_rc=$RC_FROZEN old_rc=$RC_OLD out=$OUT"
exit $(( RC_FROZEN != 0 || RC_OLD != 0 ))
