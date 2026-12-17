#!/bin/bash
set -euo pipefail
[ "$(hostname -s)" = "deepthought2" ] || { echo STOP wrong_host; exit 2; }
ROOT=/var/tmp/pbc-20261217-39-a4
STAGE=/var/tmp/pbc-20261217-48-staging
BUNDLE=/tmp/pbc-20261217-48-bundle-a1
OUT=/var/tmp/pbc-20261217-48-stage-a1
test ! -e "$STAGE" || { echo "STOP staging exists: $STAGE"; exit 2; }
test ! -e "$OUT" || { echo "STOP output exists: $OUT"; exit 2; }
mkdir -p "$OUT"
mkdir -m 700 "$STAGE"
for n in a4_job.py a4_start_check.py clientdeps clientdeps.sha256 data_cache_20261127T134927Z donor_counts_by_cell_and_fold.json folds.json launch_wrapper.py lease_runner.py observed.json pins-first-pair.json pins-full.json roster.json scripts src x_model.json; do
  cp -a "$ROOT/$n" "$STAGE/$n"
done
for f in a4_job.py lease_runner.py scripts/allocation_scope.py scripts/allocation_common.py scripts/start_services.sh scripts/start_first_pair.sh scripts/start_continuation.sh scripts/resume_after_stop.sh scripts/stop_services.sh; do
  cp -p "$BUNDLE/root/$f" "$STAGE/$f"
done
chmod 755 "$STAGE/a4_job.py" "$STAGE/a4_start_check.py" "$STAGE/lease_runner.py" "$STAGE/launch_wrapper.py" "$STAGE"/scripts/*.sh "$STAGE"/scripts/*.py
test "$(git -C "$STAGE/src" rev-parse HEAD)" = "37c2a3100ae38a81c36655b3a7821de93fb7aebc"
test -z "$(git -C "$STAGE/src" status --porcelain --untracked-files=all)"
(cd "$STAGE" && sha256sum -c clientdeps.sha256 >/dev/null)
sha256sum "$STAGE/a4_job.py" "$STAGE/lease_runner.py" "$STAGE"/scripts/allocation_common.py "$STAGE"/scripts/allocation_scope.py "$STAGE"/scripts/allocation_backstop.py "$STAGE"/scripts/pair_hours_watchdog.py "$STAGE"/scripts/start_services.sh "$STAGE"/scripts/start_first_pair.sh "$STAGE"/scripts/start_continuation.sh "$STAGE"/scripts/resume_after_stop.sh "$STAGE"/scripts/stop_services.sh "$STAGE/pins-full.json" "$STAGE/pins-first-pair.json" > "$STAGE/stage_sha.txt"
cat "$STAGE/stage_sha.txt"
date -u +%FT%TZ > "$STAGE/READY_MARKER"
echo STAGE_READY
