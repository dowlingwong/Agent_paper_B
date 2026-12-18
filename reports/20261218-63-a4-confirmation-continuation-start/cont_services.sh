#!/bin/bash
LOG=/var/tmp/pbc-20261218-63-work-a/logs
mkdir -p "$LOG"
cd /var/tmp/pbc-20261218-59-a4c || exit 90
scripts/start_services.sh > "$LOG/continuation-services.stdout" 2> "$LOG/continuation-services.stderr"
rc=$?
echo "$rc" > "$LOG/continuation-services.rc"
exit $rc
