#!/usr/bin/env bash
# compute/20261213-10 phase 3 - D.3c engineering smoke attempt 4 (launch-04b), after "D.3c launch-04 go".
# Stable remote name: d3c-smoke-launch-04b-20261214a.  One invocation, no retry.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-04/paper
HARNESS=$R/launch-04/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
LB=$R/launch-binding
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-04
LOG=$ATT/launch-04.driver.log
NOTE=$LB/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${ADD:-$LB/from-main-ADDENDUM_D3C_20261213E.md}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$R/launch-binding/launch04-candidate/launch-04b.json
RUNTIME=$R/launch-binding/launch04-candidate/runtime-04b.json
LAUNCH_SHA=261c25b4cecc8421ed4c294a9f5da9629283c021ae350a58891d036b2f40a4cd
RUNTIME_SHA=8229824f5e078937dad7cb302deb49edc3c284edd0dd079c909b9e5f90519f9b
: "${ADD_SHA:?set ADD_SHA to the published addendum E2 sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-04b-20261214a task=compute/20261213-10 phase=4 host=TASL-2 attempt=launch-04b"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-04b hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-04b hash" >&2; exit 2; }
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
echo "$RC" > "$ATT/launch-04.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
