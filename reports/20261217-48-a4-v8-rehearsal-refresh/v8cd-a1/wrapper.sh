#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-48-v8cd-a1
BUNDLE=/tmp/pbc-20261217-48-final-bundle-a6
export A4_TEST_REAL_ROOT=/var/tmp/pbc-20261217-48-rehearsal-staging
export A4_EXPECTED_CODE=fd94713181fc3f564bd269bd7fd29ee731fe45cd
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START" > "$BASE/status.log"
bash "$BUNDLE/run_cd_add4.sh" "$BASE" "$BUNDLE" "$A4_EXPECTED_CODE" > "$BASE/driver.log" 2>&1
rc=$?
echo $rc > "$BASE/rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$rc" >> "$BASE/status.log"
exit $rc
