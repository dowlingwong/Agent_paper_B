#!/usr/bin/env bash
# compute/20261213-10 phase 3 - D.3c engineering smoke attempt 3 (launch-03), after "D.3c launch-03 go".
# Stable remote name: d3c-smoke-launch-03-20261213a.  One invocation, no retry.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-r2/paper
HARNESS=$R/launch-r2/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
LB=$R/launch-binding
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-03
LOG=$ATT/launch-03.driver.log
NOTE=$LB/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=$LB/from-main-ADDENDUM_D3C_20261213D.md
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$R/runtime/launch-03.json
RUNTIME=$R/runtime/runtime-03.json
LAUNCH_SHA=815c073400928d5573506ab3d9fdcf9c61f085cc9c9110aa67ef457ec6ae0afd
RUNTIME_SHA=9b02cf104fe5a507033f16db4214322d7b7a1eabaddb7011b4cf0a399524113b
: "${ADD_SHA:?set ADD_SHA to the published addendum D sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-03-20261213a task=compute/20261213-10 phase=3 host=TASL-2 attempt=launch-03"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-03 hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-03 hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" \
    --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" \
    --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" \
    --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-03.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
