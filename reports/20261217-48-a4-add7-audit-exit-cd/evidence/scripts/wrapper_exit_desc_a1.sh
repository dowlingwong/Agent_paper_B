#!/bin/bash
set -uo pipefail
/usr/bin/python3 -B /tmp/exit_descendant.py /var/tmp/pbc-20261217-48-add7-exit-desc-a1 > /var/tmp/pbc-20261217-48-add7-exit-desc-a1.log 2>&1
rc=$?
echo "$rc" > /var/tmp/pbc-20261217-48-add7-exit-desc-a1.rc
exit "$rc"
