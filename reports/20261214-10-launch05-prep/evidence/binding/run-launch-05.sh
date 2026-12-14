#!/usr/bin/env bash
# compute/20261213-10 phase 5 - D.3c engineering smoke attempt 5 (launch-05), after "D.3c launch-05 go".
# Stable remote name: d3c-smoke-launch-05-20261214a. One invocation, no retry.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-04c/paper
HARNESS=$R/launch-04c/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
C=$R/launch-binding/launch05
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-05
LOG=$ATT/launch-05.driver.log
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${ADD:-$C/ADDENDUM_D3C_20261214F.md}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$C/launch-05.json
RUNTIME=$C/runtime-05.json
LAUNCH_SHA=6ffe7c3350388ed773a80bb043cc651538ff82f7591d04ea09dff9cb9dc4b838
RUNTIME_SHA=c857b71b4ccd04df12d9dc7f6d4d9433ba565cd8139eb9864224e224b9f0a594
: "${ADD_SHA:?set ADD_SHA to the published addendum F sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-05-20261214a task=compute/20261213-10 phase=5 host=TASL-2 attempt=launch-05"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-05 hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-05 hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-05.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
