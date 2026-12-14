#!/usr/bin/env bash
# compute/20261213-10 route 1 RT-1/RT-2: corrected focused final-fixture lanes.
set -euo pipefail
ROOT=/home/dowling/r1_tracks/d3c_route1_rt_focused_20261214b
SRC=/home/dowling/r1_tracks/d3c_route1_rt_20261214a
PY=/home/dowling/r1_tracks/d3c_smoke_20261213b/envs/torch312-np244/bin/python
test ! -e "$ROOT" || { echo "STOP: root exists"; exit 2; }
mkdir -p "$ROOT"
exec > >(tee -a "$ROOT/run.log") 2>&1
echo "[$(date -u +%FT%TZ)] remote-name=d3c-route1-rt-focused-20261214b task=compute/20261213-10 host=$(hostname)"
cd "$SRC/paper_tip"
export PYTHONDONTWRITEBYTECODE=1 COPYFILE_DISABLE=1
AR_HARNESS_ROOT="$SRC/harness_tip" D3C_LAUNCH_HARNESS=51c4a1695ad04b2a0bf87f3bc017d9ffffc59b09 \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py \
  > "$ROOT/final-fixture-new.log" 2>&1 || true
AR_HARNESS_ROOT="$SRC/harness_base" D3C_LAUNCH_HARNESS=100dd560a3819853aebe2d366eca581e0bd3014a \
  "$PY" -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_final_fixture_receipt.py r1/tests/test_d3c_smoke_harness.py \
  > "$ROOT/final-fixture-old.log" 2>&1 || true
echo "new: $(tail -1 "$ROOT/final-fixture-new.log")"
echo "old: $(tail -1 "$ROOT/final-fixture-old.log")"
(cd "$ROOT" && sha256sum run.log final-fixture-new.log final-fixture-old.log > SHA256SUMS)
echo "D3C_ROUTE1_RT_FOCUSED_DONE $(date -u +%FT%TZ)" | tee "$ROOT/DONE"
