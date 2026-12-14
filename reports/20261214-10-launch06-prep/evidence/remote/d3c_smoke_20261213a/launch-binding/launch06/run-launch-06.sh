#!/usr/bin/env bash
# compute/20261213-10 phase 6 - D.3c engineering smoke attempt 6 (launch-06), after "D.3c launch-06 go".
# Stable remote name: d3c-smoke-launch-06-20261214a. One invocation, no retry.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-06/paper
HARNESS=$R/launch-06/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
C=$R/launch-binding/launch06
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-06
LOG=$ATT/launch-06.driver.log
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${ADD:-$C/ADDENDUM_D3C_20261214G.md}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$C/launch-06.json
RUNTIME=$C/runtime-06.json
LAUNCH_SHA=c061c881db0ae7064d15e81f75d7a7592bc12ac1a56820f4b10a7be2ed1893e2
RUNTIME_SHA=7444eebb27db544c8bfcab645f9ccd67d6dee7542829e0a18dafc01d1412902e
: "${ADD_SHA:?set ADD_SHA to the published addendum G sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-06-20261214a task=compute/20261213-10 phase=6 host=TASL-2 attempt=launch-06"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-06 hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-06 hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-06.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
