#!/usr/bin/env bash
# compute/20261213-10 phase 7 - D.3c engineering smoke attempt 7 (launch-07), after "D.3c launch-07 go".
# Stable remote name: d3c-smoke-launch-07-20261214a. One invocation, no retry.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-07/paper
HARNESS=$R/launch-07/harness
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
C=$R/launch-binding/launch07
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-07
LOG=$ATT/launch-07.driver.log
NOTE=$R/launch-binding/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md
ADD=${ADD:-$C/ADDENDUM_D3C_20261214H.md}
NOTE_SHA=519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440
LAUNCH=$C/launch-07.json
RUNTIME=$C/runtime-07.json
LAUNCH_SHA=8cd600a767009dd0f495447ce6ea006e8c1f4a22ff8f7d919ed2eef032258b16
RUNTIME_SHA=f13442cc9c13a72143bc25b973ed493b2fa4c426e4cb75d26a6d5ec5c17aa93d
: "${ADD_SHA:?set ADD_SHA to the published addendum H sha256}"
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-07-20261214a task=compute/20261213-10 phase=7 host=TASL-2 attempt=launch-07"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$NOTE" "$ADD" "$LAUNCH" "$RUNTIME" || exit 2
[ "$(sha256sum "$NOTE" | cut -d' ' -f1)" = "$NOTE_SHA" ] || { echo "STOP: note hash" >&2; exit 2; }
[ "$(sha256sum "$ADD" | cut -d' ' -f1)" = "$ADD_SHA" ] || { echo "STOP: addendum hash" >&2; exit 2; }
[ "$(sha256sum "$LAUNCH" | cut -d' ' -f1)" = "$LAUNCH_SHA" ] || { echo "STOP: launch-07 hash" >&2; exit 2; }
[ "$(sha256sum "$RUNTIME" | cut -d' ' -f1)" = "$RUNTIME_SHA" ] || { echo "STOP: runtime-07 hash" >&2; exit 2; }
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$NOTE" --note-sha256 "$NOTE_SHA" \
    --binding "$ADD" --binding-sha256 "$ADD_SHA" \
    --launch "$LAUNCH" --runtime "$RUNTIME" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-07.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
