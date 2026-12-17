#!/bin/bash
set -uo pipefail
BASE=/var/tmp/pbc-20261217-48-add7-audit-plant-a1
/usr/bin/python3 -B /tmp/audit_scope_plant.py /var/tmp/pbc-20261217-48-add7-staging "$BASE" > /var/tmp/pbc-20261217-48-add7-audit-plant-a1.log 2>&1
rc=$?
echo "$rc" > /var/tmp/pbc-20261217-48-add7-audit-plant-a1.rc
exit "$rc"
