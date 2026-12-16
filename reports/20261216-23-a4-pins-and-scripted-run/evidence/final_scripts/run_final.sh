#!/bin/bash
# compute/20261216-23 part 2 on deepthought: deploy final pins at main 361e40628 and
# run one scripted test of the real scripts in a fresh /tmp base. No service on the
# real root and no campaign.
set -uo pipefail
KEY=pbc-20261216-23-final-pins-run
OUT=/tmp/$KEY
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1
echo "START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) key=$KEY"
echo "MAIN_EXPECTED=361e406289eaf037c19d4c19814df537312ee610"
bash /tmp/pbc-20261216-23-prep/evidence/final_update.sh 361e406289eaf037c19d4c19814df537312ee610
rc1=$?
echo "final_update_rc=$rc1"
if [ "$rc1" -ne 0 ]; then
  echo "FINAL_UPDATE_FAILED"
  echo "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ) final_update_rc=$rc1"
  exit 2
fi
mkdir -p "$OUT/final_update_evidence"
cp -a /tmp/pbc-20261216-23-prep/evidence/*.json /tmp/pbc-20261216-23-prep/evidence/*.txt \
      /tmp/pbc-20261216-23-prep/evidence/*.out /tmp/pbc-20261216-23-prep/evidence/*.err \
      /tmp/pbc-20261216-23-prep/evidence/*.rc "$OUT/final_update_evidence/" 2>/dev/null
cp -a /tmp/pbc-20261216-23-prep/evidence/pins-full.json /tmp/pbc-20261216-23-prep/evidence/pins-first-pair.json "$OUT/final_update_evidence/" 2>/dev/null
BASE=/tmp/pbc-20261216-23f
if [ -e "$BASE" ]; then
  echo "STOP: fresh scripted base already exists: $BASE"
  echo "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ) final_update_rc=0 BASE_EXISTS"
  exit 3
fi
bash /tmp/pbc-20261216-23-prep/evidence/run_scripted.sh "$BASE"
rc2=$?
echo "scripted_rc=$rc2"
cp -a "$BASE/result.json" "$OUT/scripted_result.json" 2>/dev/null || true
cp -a "$BASE/out" "$OUT/scripted_out" 2>/dev/null || true
echo "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ) final_update_rc=$rc1 scripted_rc=$rc2"
exit "$rc2"
