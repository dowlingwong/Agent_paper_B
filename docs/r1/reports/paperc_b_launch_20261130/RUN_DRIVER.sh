#!/bin/bash
# Paper C measurement (b) serial roster driver (compute/20261130-10).
# One root at a time; the roster lock is held for the whole run.
set -euo pipefail

B=/ceph/dwong/paperc_measure_b_20261130
PAPER="$B/paper"
SPEC="$B/SIGNED_SPEC.json"
HARNESS=/work/dwong/paperb/src/autoresearch_harness
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
LOCK=/tmp/paperc_measure_b.roots.lock
OUTROOT=/ceph/dwong/paperc_measure_b/20261130T0300Z/out
SCRATCHROOT=/tmp/paperc_measure_b_20261130T0300Z

mkdir -p "$OUTROOT" "$SCRATCHROOT"

export AR_HARNESS_ROOT="$HARNESS"
export LLAMACPP_BASE_URL=http://127.0.0.1:18095/v1
export PYTHONPATH="$PAPER/paperC/src"
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1

exec 9>"$LOCK"
flock -n 9 || { echo "STOP: roster lock $LOCK is held"; exit 4; }

cd "$PAPER"
echo "ROSTER_START utc=$(date -u +%FT%TZ) paper=$(git rev-parse HEAD) spec=$(sha256sum "$SPEC" | cut -d' ' -f1) harness=$(git -C "$HARNESS" rev-parse HEAD) base_url=$LLAMACPP_BASE_URL"

ROOTS=(
  digits_mlp:62000 digits_mlp:62001 digits_mlp:62002 digits_mlp:62003 digits_mlp:62004 digits_mlp:62005
  tabular_mlp:62006 tabular_mlp:62007 tabular_mlp:62008 tabular_mlp:62009 tabular_mlp:62010 tabular_mlp:62011
)

for pair in "${ROOTS[@]}"; do
  node=${pair%%:*}
  seed=${pair##*:}
  out="$OUTROOT/${node}__s${seed}"
  scratch="$SCRATCHROOT/${node}__s${seed}"
  if [ -e "$out" ] || [ -e "$scratch" ]; then
    echo "STOP: existing path out=$out scratch=$scratch"
    exit 5
  fi
  echo "ROOT_START node=$node seed=$seed utc=$(date -u +%FT%TZ)"
  set +e
  taskset -c 0-15 "$PY" -m paperc.guarded_first_accept \
    --paper "$PAPER" --spec "$SPEC" --node "$node" --seed "$seed" \
    --out "$out" --scratch "$scratch"
  rc=$?
  set -e
  echo "ROOT_DONE node=$node seed=$seed rc=$rc utc=$(date -u +%FT%TZ)"
  if [ "$rc" -ne 0 ]; then
    echo "ROSTER_ABORT node=$node seed=$seed rc=$rc utc=$(date -u +%FT%TZ)"
    exit "$rc"
  fi
done

echo "ROSTER_DONE utc=$(date -u +%FT%TZ)"
