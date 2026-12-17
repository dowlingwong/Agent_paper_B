#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-42-rehearsal-a2
OUT=/var/tmp/pbc-20261217-42-rehearsal-a2-ctl
STAGE_SRC=/tmp/pbc-20261217-42-cases-bundle
mkdir -p "$OUT"
export A4_TEST_REAL_ROOT=/var/tmp/pbc-20261217-42-staging
bash "$STAGE_SRC/run_scripted_42_full.sh" "$BASE" "$STAGE_SRC" > "$OUT/controller.log" 2>&1
echo $? > "$OUT/rc"
