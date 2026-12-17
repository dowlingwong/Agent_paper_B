#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-48-v8refresh-b3
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START" > "$BASE.status.log"
bash /tmp/pbc-20261217-48-v8refresh-b3.sh > "$BASE.log" 2>&1
rc=$?
echo $rc > "$BASE.rc"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) END rc=$rc" >> "$BASE.status.log"
exit $rc
