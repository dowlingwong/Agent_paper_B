#!/bin/bash
LOG=/var/tmp/pbc-20261218-63-work-a/logs
mkdir -p "$LOG"
cd /var/tmp/pbc-20261218-59-a4c || exit 90
scripts/start_continuation.sh pbc-20261218-63-continuation > "$LOG/continuation.stdout" 2> "$LOG/continuation.stderr"
rc=$?
echo "$rc" > "$LOG/continuation.rc"
exit $rc
