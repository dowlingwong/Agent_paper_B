#!/bin/bash
set -u
ROOT=/tmp/pbc-20261216-11-fold-bundle-attempt2
SRC=/tmp/pbc-20261216-10-a4-reduced-x-b/src
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1
export TOKENIZERS_PARALLELISM=false
cd "$ROOT" || exit 97
git -C "$SRC" fetch --no-tags origin main > "$ROOT/fetch_paper_origin.log" 2>&1
{
  echo "host=$(hostname)"
  echo "start_utc=$(date -u +%FT%TZ)"
  echo "clone_head=$(git -C "$SRC" rev-parse HEAD)"
  echo "clone_origin_main=$(git -C "$SRC" rev-parse refs/remotes/origin/main)"
  echo "remote_main=$(git -C "$SRC" ls-remote origin refs/heads/main | awk "{print \$1}")"
} > "$ROOT/before.txt"
PYTHONPATH="$SRC" /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_materialize \
  --folds /work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json \
  --sweep1-table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
  --sweep1-release /work/dwong/s2_release_20261123/release_sweep1_traindev \
  --sweep1-receipt f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1 \
  --sweep1-index /work/dwong/s2_audit_20261122/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json \
  --sweep1-paper-root /work/dwong/s2_audit_20261122/paper \
  --sweep1-classification /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep_classification_20261028.json \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --sweep2-release /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --sweep2-receipt de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c \
  --sweep2-index /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json \
  --sweep2-paper-root /work/dwong/s2_audit_20261122/paper \
  --out /work/dwong/paperb/kev_fold_rows_v1/attempt-02 > "$ROOT/materialize.log" 2>&1
rc1=$?
echo "materialize_rc=$rc1 utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS_MATERIALIZE"
rc2=99
if [ "$rc1" -eq 0 ]; then
  PYTHONPATH="$SRC" /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_inputs build \
    --folds /work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json \
    --rows-jsonl /work/dwong/paperb/kev_fold_rows_v1/attempt-02/rows.jsonl \
    --out /work/dwong/paperb/kev_fold_inputs_v1/attempt-02 > "$ROOT/build.log" 2>&1
  rc2=$?
  echo "build_rc=$rc2 utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS_BUILD"
fi
echo "fold_inputs_done materialize_rc=$rc1 build_rc=$rc2 utc=$(date -u +%FT%TZ)" > "$ROOT/STATUS"
exit 0
