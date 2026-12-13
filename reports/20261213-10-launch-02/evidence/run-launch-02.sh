#!/usr/bin/env bash
# compute/20261213-10 phase 2 - D.3c engineering smoke attempt 2 (launch-02), after "D.3c launch-02 go".
# Stable remote name: d3c-smoke-launch-02-20261213a
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-r2/paper
HARNESS=$R/launch-r2/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
LB=$R/launch-binding
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-02
LOG=$ATT/launch-02.driver.log
NOTE=$LB/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=$LB/from-main-ADDENDUM_D3C_20261213C.md
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
ADD_SHA=17430fcd44090c10f7bddc6ce1792d2c27fea3c60892d15f1949e4505a44e749
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-02-20261213a task=compute/20261213-10 phase=2 host=TASL-2 attempt=launch-02"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$R/runtime/launch-02.json" "$R/runtime/runtime-02.json" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" \
    --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" \
    --binding-sha256 "$ADD_SHA" \
    --launch "$R/runtime/launch-02.json" \
    --runtime "$R/runtime/runtime-02.json" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-02.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
