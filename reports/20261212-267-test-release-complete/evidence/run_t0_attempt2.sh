#!/bin/bash
set -euo pipefail
DRIVER=/work/dwong/test_release_20261212/attempt2
PAPER=/work/dwong/test_release_20261212/paper
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
HARNESS=/ceph/dwong/r1_prepare_20261025/r1_c3_sweep_ENGINEERING_ONLY_20261027_2YSBbw/autoresearch_harness
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONPATH="$PAPER"
umask 077
trap 'rc=$?; printf "DRIVER_EXIT=%s\n" "$rc" > "$DRIVER/status.txt"; printf "DRIVER_EXIT=%s\n" "$rc"' EXIT
{
  printf "START %s\n" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  cd "$PAPER"
  git fetch origin --prune
  test "$(git rev-parse HEAD)" = "70ba7fcee49eb864c6e2a22463c60bade2f50821"
  test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
  test -z "$(git status --porcelain --untracked-files=no)"
  printf "HEAD=%s\nMAIN=%s\n" "$(git rev-parse HEAD)" "$(git rev-parse origin/main)"
  sha256sum r1/c3/release.py r1/c3/release_prerequisites.py r1/c3/release_checks.py
  echo "=== preflight: T0 test-release prerequisites ==="
  "$PY" -B -m r1.c3.release_prerequisites --tier T0 --stage test --repo-root "$PWD" > "$DRIVER/preflight-t0.json"
  echo "preflight-t0 rc=$?"
  echo "=== sweep1 test release (attempt 2) ==="
  "$PY" -B -m r1.c3.release --stage test --source sweep1 \
    --table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
    --audit /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output \
    --out /work/dwong/s2_release_20261123/release_sweep1_traindev \
    --paper-root "$PAPER" \
    --index "$PAPER/results/r1/pilot/C3_sweep_index_20261028T033315Z.json" \
    --classification "$PAPER/results/r1/evidence/C3_sweep_classification_20261028.json"
  echo "sweep1 rc=$?"
  sha256sum /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json
  echo "=== sweep2 test release (attempt 2) ==="
  "$PY" -B -m r1.c3.release --stage test --source sweep2 \
    --table /work/dwong/s2_audit_20261122/table \
    --audit /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_audit_EVIDENCE_20261122T164726Z \
    --out /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
    --paper-root "$PAPER" \
    --index "$PAPER/docs/r1/reports/s2_audit_20261121/precondition2/C3_sweep2_index_s2ev-20261119-a.json"
  echo "sweep2 rc=$?"
  sha256sum /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json
  printf "DONE %s\n" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} 2>&1 | tee -a "$DRIVER/driver.log"
