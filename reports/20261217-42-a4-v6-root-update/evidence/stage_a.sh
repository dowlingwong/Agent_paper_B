#!/bin/bash
set -euo pipefail
ROOT=/var/tmp/pbc-20261217-39-a4
STAGE=/var/tmp/pbc-20261217-42-staging
BUNDLE=/tmp/pbc-20261217-42-bundle
OUT=/tmp/pbc-20261217-42-stage-a1
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
mkdir -p "$OUT"
[ "$(hostname -s)" = "deepthought2" ] || { echo STOP wrong_host; exit 2; }
for d in batch-output audit start-checks lease-records service-records service-logs r1_locks; do test ! -e "$ROOT/$d" || { echo "STOP real root has $d"; exit 2; }; done
[ ! -e "$STAGE" ] || { echo "STOP staging exists $STAGE"; exit 2; }
mkdir -m 700 "$STAGE"
for n in a4_job.py a4_start_check.py clientdeps clientdeps.sha256 data_cache_20261127T134927Z donor_counts_by_cell_and_fold.json folds.json launch_wrapper.py lease_runner.py observed.json pins-first-pair.json pins-full.json roster.json scripts src x_model.json; do
  cp -a "$ROOT/$n" "$STAGE/$n"
done
chmod 755 "$STAGE/a4_job.py" "$STAGE/a4_start_check.py" "$STAGE/lease_runner.py" "$STAGE/launch_wrapper.py" "$STAGE"/scripts/*.sh "$STAGE"/scripts/*.py
test "$(git -C "$STAGE/src" rev-parse HEAD)" = "137dadabdb5e2ea91712a35143f444ee1f440932"
test -z "$(git -C "$STAGE/src" status --porcelain --untracked-files=all)"
(cd "$STAGE" && sha256sum -c clientdeps.sha256 >/dev/null)
# verify staging files match root A for static list
sha256sum "$STAGE/a4_job.py" "$STAGE/pins-full.json" "$STAGE/pins-first-pair.json" "$STAGE/launch_wrapper.py" "$STAGE/lease_runner.py" > "$OUT/stage_sha.txt"
cat "$OUT/stage_sha.txt"
echo "STAGE_READY"
