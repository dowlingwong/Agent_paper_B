#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-48-add7-cd-a2
BUNDLE=/tmp/pbc-20261217-48-add7-bundle-a1
export A4_TEST_REAL_ROOT=/var/tmp/pbc-20261217-48-add7-staging
export A4_EXPECTED_CODE=e65f9afeee06545f5d1305f472d3d49b93b70b4c
mkdir -p "$BASE"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START" > "$BASE/status.log"
bash "$BUNDLE/run_cd_add4.sh" "$BASE" "$BUNDLE" "$A4_EXPECTED_CODE" > "$BASE/driver.log" 2>&1
rc=$?
echo "$rc" > "$BASE/rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$rc" >> "$BASE/status.log"
exit "$rc"
