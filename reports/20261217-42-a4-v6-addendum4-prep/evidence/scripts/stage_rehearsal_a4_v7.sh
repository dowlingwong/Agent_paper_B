#!/bin/bash
set -euo pipefail
[ "$#" -eq 3 ] || { echo "usage: $0 RUN_ROOT STAGE_DIR EXPECTED_COMMIT" >&2; exit 64; }
ROOT="$1"; STAGE="$2"; EXPECT="$3"
PY=/home/dwong/anaconda3/bin/python3
test ! -e "$STAGE" || { echo "STOP staging path already exists: $STAGE" >&2; exit 2; }
[ "$(hostname -s)" = "deepthought2" ] || { echo STOP wrong_host; exit 2; }
mkdir -m 700 "$STAGE"
for d in batch-output audit start-checks lease-records service-records service-logs r1_locks; do
  test ! -e "$ROOT/$d" || { echo "STOP real root has $d"; exit 2; }
done
test ! -e "$STAGE/READY_MARKER" || { echo "STOP staging already marked ready"; exit 2; }
for n in a4_job.py a4_start_check.py clientdeps clientdeps.sha256 data_cache_20261127T134927Z donor_counts_by_cell_and_fold.json folds.json launch_wrapper.py lease_runner.py observed.json pins-first-pair.json pins-full.json roster.json scripts src x_model.json; do
  cp -a "$ROOT/$n" "$STAGE/$n"
done
chmod 755 "$STAGE/a4_job.py" "$STAGE/a4_start_check.py" "$STAGE/lease_runner.py" "$STAGE/launch_wrapper.py" "$STAGE"/scripts/*.sh "$STAGE"/scripts/*.py
test "$(git -C "$STAGE/src" rev-parse HEAD)" = "$EXPECT"
test -z "$(git -C "$STAGE/src" status --porcelain --untracked-files=all)"
(cd "$STAGE" && sha256sum -c clientdeps.sha256 >/dev/null)
sha256sum "$STAGE/a4_job.py" "$STAGE/scripts/allocation_common.py" "$STAGE/scripts/allocation_backstop.py" "$STAGE/scripts/pair_hours_watchdog.py" "$STAGE/pins-full.json" "$STAGE/pins-first-pair.json" "$STAGE/launch_wrapper.py" "$STAGE/lease_runner.py" > "$STAGE/stage_sha.txt"
cat "$STAGE/stage_sha.txt"
date -u +%FT%TZ > "$STAGE/READY_MARKER"
echo "STAGE_READY $STAGE"
