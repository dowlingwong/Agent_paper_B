#!/bin/bash
set -u
WORK=/var/tmp/pbc-20261218-61-add1-work-b
PY=/home/dwong/anaconda3/bin/python3
cd "$WORK"
echo "START $(date -u +%FT%TZ) host=$(hostname -s)"
"$PY" -B copy_call_b.py > copycall.out 2> copycall.err
echo $? > copycall.rc
echo "COPYCALL_RC=$(cat copycall.rc) $(date -u +%FT%TZ)"
echo "END $(date -u +%FT%TZ)"
