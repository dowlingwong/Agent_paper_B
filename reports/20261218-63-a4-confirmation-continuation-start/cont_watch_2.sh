#!/bin/bash
LOG=/var/tmp/pbc-20261218-63-work-a/logs
mkdir -p "$LOG"
/usr/bin/python3 -B /var/tmp/pbc-20261218-63-work-a/watch_loop.py >> "$LOG/watch-cont-2.log" 2>> "$LOG/watch-cont-2.err"
rc=$?
echo "$rc" > "$LOG/watch-cont-2.rc"
exit $rc
