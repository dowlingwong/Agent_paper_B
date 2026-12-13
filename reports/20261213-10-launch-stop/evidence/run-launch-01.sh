#!/usr/bin/env bash
# compute/20261213-10 phase 2 - D.3c engineering smoke launch-01 (engineering only)
# Stable remote name: d3c-smoke-launch-20261213c
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
PAPER=$R/launch-r2/paper
HARNESS=$R/harness
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
LB=$R/launch-binding
ATT=$R/attempts/d3c-smoke-20261213b
OUT=$ATT/launch-01
LOG=$ATT/launch-01.driver.log
mkdir -p "$ATT"
exec > >(tee -a "$LOG") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-smoke-launch-20261213c task=compute/20261213-10 phase=2 host=TASL-2 attempt=launch-01"
echo "[$(date -u +%FT%TZ)] interpreter=$PY"
sha256sum "$LB/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md" "$LB/from-main-ADDENDUM_D3C_20261213B.md" "$R/runtime/launch.json" "$R/runtime/runtime.json" || exit 2
if [ -e "$OUT" ] || [ -L "$OUT" ]; then echo "[$(date -u +%FT%TZ)] STOP: attempt root exists" >&2; exit 2; fi
cd "$PAPER" || exit 2
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$PAPER" PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1 \
  "$PY" -m r1.c3.d3c_smoke \
    --note "$LB/from-main-D3C_SMOKE_AUTHORIZATION_20261213.md" \
    --note-sha256 519ff57ea324680a3dac75a616ebb6a9dddc000df178e8e8347bc03f5ffb0440 \
    --binding "$LB/from-main-ADDENDUM_D3C_20261213B.md" \
    --binding-sha256 e0b87f6eb5c64ffc2666eca67011d5da754aeef0c498b4f48b09786932997b66 \
    --launch "$R/runtime/launch.json" \
    --runtime "$R/runtime/runtime.json" \
    --out-root "$OUT"
RC=$?
echo "$RC" > "$ATT/launch-01.exit"
echo "[$(date -u +%FT%TZ)] driver rc=$RC"
exit $RC
