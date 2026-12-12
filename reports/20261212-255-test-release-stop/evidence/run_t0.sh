#!/bin/bash
set -euo pipefail
DRIVER=/work/dwong/test_release_20261212
PAPER=$DRIVER/paper
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
umask 077
trap 'rc=$?; printf "DRIVER_EXIT=%s\n" "$rc" > "$DRIVER/status.txt"; printf "DRIVER_EXIT=%s\n" "$rc"' EXIT
{
  printf 'START %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  cd "$PAPER"
  git fetch origin --prune
  test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
  test -z "$(git status --porcelain --untracked-files=no)"
  printf 'HEAD=%s\nMAIN=%s\n' "$(git rev-parse HEAD)" "$(git rev-parse origin/main)"
  sha256sum r1/c3/release.py r1/c3/release_prerequisites.py
  echo '=== preflight: T0 test-release prerequisites ==='
  "$PY" -B -m r1.c3.release_prerequisites --tier T0 --stage test --repo-root "$PWD" > "$DRIVER/preflight.json"
  "$PY" -B - <<'PY'
import json
d=json.load(open('/work/dwong/test_release_20261212/preflight.json'))
print(json.dumps({k:d[k] for k in ('tier','gate_sha256','builder_sha256','test_row_commit','g5_code_pin_supersession')}, sort_keys=True))
print('a4', json.dumps(d['a4'], sort_keys=True))
print('unit5', d['unit5_chain_check']['status'], 'campaigns', d['unit5_chain_check'].get('campaigns'))
PY
  echo '=== sweep1 test release ==='
  "$PY" -B -m r1.c3.release --stage test --source sweep1 \
    --table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
    --audit /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/output \
    --out /work/dwong/s2_release_20261123/release_sweep1_traindev \
    --paper-root /work/dwong/s2_audit_20261122/paper \
    --index /work/dwong/s2_audit_20261122/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json \
    --classification /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep_classification_20261028.json
  echo '=== sweep2 test release ==='
  "$PY" -B -m r1.c3.release --stage test --source sweep2 \
    --table /work/dwong/s2_audit_20261122/table \
    --audit /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_audit_EVIDENCE_20261122T164726Z \
    --out /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
    --paper-root /work/dwong/s2_audit_20261122/paper \
    --index /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json
  echo '=== receipts (sha256) ==='
  sha256sum /work/dwong/s2_release_20261123/release_sweep1_traindev/sweep1/test/RECEIPT.json \
            /work/dwong/s2_release_20261122/release_sweep2_traindev_v2/sweep2/test/RECEIPT.json
  printf 'DONE %s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} 2>&1 | tee -a "$DRIVER/driver.log"
