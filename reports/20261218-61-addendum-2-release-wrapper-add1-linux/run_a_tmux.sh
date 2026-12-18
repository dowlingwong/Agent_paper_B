#!/bin/bash
set -u
WORK=/var/tmp/pbc-20261218-61-add2-work-a3
PY=/home/dwong/anaconda3/bin/python3
cd "$WORK"
echo "START $(date -u +%FT%TZ) host=$(hostname -s)"
"$PY" -B setup_add2.py > setup.out 2> setup.err
echo $? > setup.rc
echo "SETUP_RC=$(cat setup.rc) $(date -u +%FT%TZ)"
if [ "$(cat setup.rc)" = "0" ]; then
  "$PY" -B run_add2_a.py > run_a.out 2> run_a.err
  echo $? > run_a.rc
  echo "RUN_A_RC=$(cat run_a.rc) $(date -u +%FT%TZ)"
fi
echo "END $(date -u +%FT%TZ)"
