#!/bin/bash
set -euo pipefail
WORK=/home/dowling/r1_tracks/t1_tasl/release_driver_t1-traindev-release-20261206-neg-inf-a1
D=$WORK/work
OUT=$WORK/attempt2-test
P=/home/dowling/r1_tracks/t1_tasl/release-checkout-20261212-test
PY=/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python
NOTE=docs/r1/authorizations/c3_t1_labels_20261128.md
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
umask 077
trap 'rc=$?; printf "DRIVER_EXIT=%s\n" "$rc" > "$OUT/status-test.txt"; printf "DRIVER_EXIT=%s\n" "$rc"' EXIT
{
  printf "START %s\n" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  cd "$P"
  git fetch origin --prune
  test "$(git rev-parse HEAD)" = "70ba7fcee49eb864c6e2a22463c60bade2f50821"
  test "$(git rev-parse HEAD)" = "$(git rev-parse origin/main)"
  test -z "$(git status --porcelain --untracked-files=no)"
  printf "HEAD=%s\nMAIN=%s\nPY=%s\n" "$(git rev-parse HEAD)" "$(git rev-parse origin/main)" "$("$PY" -V 2>&1)"
  sha256sum r1/c3/release.py r1/c3/release_prerequisites.py r1/c3/release_checks.py sweep2/t1_tasl/g5_tasl.py
  test ! -e "$D/release/g5/test"
  test ! -e "$D/evidence/evaluation_block.jsonl"
  echo "=== preflight: T1 test-release prerequisites ==="
  "$PY" -B -m r1.c3.release_prerequisites --tier T1 --stage test --repo-root "$PWD" > "$OUT/preflight-t1.json"
  echo "preflight-t1 rc=$?"
  echo "=== g5 assemble test stage ==="
  "$PY" -B sweep2/t1_tasl/g5_tasl.py assemble sweep2/t1_tasl/g5_tasl_spec.json --stage test \
    --table "$D/table" --evidence "$D/evidence" --note "$NOTE" \
    --addendum-spec sweep2/t1_tasl/g5_tasl_addendum_mlgym_titanic_20261128.json \
    > "$OUT/assemble-test.log" 2>&1
  echo "assemble rc=$?"
  echo "=== g5 test release ==="
  "$PY" -B -m r1.c3.release --stage test --source g5 \
    --table "$D/table" --audit "$D/evidence" --out "$D/release" > "$OUT/release-test.log" 2>&1
  echo "release rc=$?"
  sha256sum "$D/release/g5/test/RECEIPT.json"
  printf "DONE %s\n" "$(date -u +%Y-%m-%dT%H:%M:%SZ)"
} 2>&1 | tee -a "$OUT/driver-test.log"
