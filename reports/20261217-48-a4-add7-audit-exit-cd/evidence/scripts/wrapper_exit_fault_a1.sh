#!/bin/bash
set -uo pipefail
/usr/bin/python3 -B /tmp/exit_fault_persist.py /var/tmp/pbc-20261217-48-add7-staging /var/tmp/pbc-20261217-48-add7-exit-fault-a1 > /var/tmp/pbc-20261217-48-add7-exit-fault-a1.log 2>&1
rc=$?
echo "$rc" > /var/tmp/pbc-20261217-48-add7-exit-fault-a1.rc
exit "$rc"
