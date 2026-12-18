#!/bin/bash
set -u
WORK=/var/tmp/pbc-20261218-61-add2-work-b
PY=/home/dwong/anaconda3/bin/python3
SHARED=/work/dwong/pbc-20261218-61-add2
cd "$WORK"
echo "START $(date -u +%FT%TZ) host=$(hostname -s)"
wait_ok=0
for i in $(seq 1 180); do
  if [ -f "$SHARED/copy-kill_between/confirmation-analysis-consumed.json" ] && \
     grep -q '"job_id": "fixture-add2-kill-between-1"' "$SHARED/copy-kill_between/confirmation-analysis-consumed.json"; then
    wait_ok=1
    break
  fi
  sleep 5
done
echo "WAIT_OK=$wait_ok $(date -u +%FT%TZ)"
if [ "$wait_ok" = "1" ]; then
  "$PY" -B copy_call_add2_b.py > copycall.out 2> copycall.err
  echo $? > copycall.rc
  echo "COPYCALL_RC=$(cat copycall.rc) $(date -u +%FT%TZ)"
else
  echo "KILL_BETWEEN_COPY_RECORD_NOT_READY" >&2
  echo 2 > copycall.rc
fi
echo "END $(date -u +%FT%TZ)"
