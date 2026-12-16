#!/bin/bash
# Attempt 2 of the compute/20261216-23 scripted run in a fresh /tmp base.
# Attempt 1 (/tmp/pbc-20261216-23f) is preserved; the final pins are already deployed at main 361e40628.
set -uo pipefail
KEY=pbc-20261216-23-final-pins-run-a2
OUT=/tmp/$KEY
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1
echo "START $(date -u +%Y-%m-%dT%H:%M:%SZ) host=$(hostname) key=$KEY"
BASE=/tmp/pbc-20261216-23g
if [ -e "$BASE" ]; then
  echo "STOP: fresh base exists: $BASE"
  exit 3
fi
bash /tmp/pbc-20261216-23-prep/evidence/run_scripted.sh "$BASE"
rc=$?
echo "scripted_rc=$rc"
cp -a "$BASE/result.json" "$OUT/scripted_result.json" 2>/dev/null || true
cp -a "$BASE/out" "$OUT/scripted_out" 2>/dev/null || true
cp -a "$BASE/root/start-checks" "$OUT/start-checks" 2>/dev/null || true
cp -a "$BASE/root/batch-output/batch_result.json" "$OUT/batch_result.json" 2>/dev/null || true
cp -a "$BASE/root/limit-batch/batch_result.json" "$OUT/limit_batch_result.json" 2>/dev/null || true
echo "DONE $(date -u +%Y-%m-%dT%H:%M:%SZ) scripted_rc=$rc"
exit "$rc"
