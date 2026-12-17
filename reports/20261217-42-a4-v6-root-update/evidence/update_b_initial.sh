#!/bin/bash
set -euo pipefail
ROOT=/work/dwong/pbc-20261217-39-a4/campaign-copy
ALIAS=/var/tmp/pbc-20261217-39-a4
OUT=/tmp/pbc-20261217-42-update-b1
BUNDLE=/tmp/pbc-20261217-39-bundle-v4
EXPECT=137dadabdb5e2ea91712a35143f444ee1f440932
OLD_A4=4f4cb83bcd387202ba7364da77ee6108a8675b1f44aabb9251e8c368acd69efa
NEW_A4=a205eccd7506fa9da038ec6710713cdc0708567e5a69602b1639d4c302fe6489
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
mkdir -p "$OUT/prep/evidence" "$OUT/prep/tmp"
cd "$ROOT"
echo "HOST=$(hostname -s) START=$(date -u +%FT%TZ)"
[ "$(hostname -s)" = "deepthought" ] || { echo STOP wrong_host; exit 2; }
[ -L "$ALIAS" ] && [ "$(readlink -f "$ALIAS")" = "$ROOT" ] || { echo STOP alias_mismatch; exit 2; }
for d in batch-output audit start-checks lease-records service-records service-logs r1_locks; do test ! -e "$ROOT/$d" || { echo "STOP pre-existing $d"; exit 2; }; done
[ "$(sha256sum a4_job.py | cut -d' ' -f1)" = "$OLD_A4" ] || { echo "STOP a4_job not old"; exit 2; }
cp -p pins-full.json "$OUT/pins-full-v6-add4.json"
cp -p pins-first-pair.json "$OUT/pins-first-pair-v6-add4.json"
git -C src fetch -q origin refs/heads/main
git -C src cat-file -e "$EXPECT^{commit}"
git -C src checkout -q --detach --no-overwrite-ignore "$EXPECT"
test "$(git -C src rev-parse HEAD)" = "$EXPECT"
test -z "$(git -C src status --porcelain --untracked-files=all)"
cp "$OUT/a4_job_42.py" "$ROOT/a4_job.py"
chmod 755 a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py scripts/*.sh scripts/*.py
[ "$(sha256sum a4_job.py | cut -d' ' -f1)" = "$NEW_A4" ]
[ -f "$OUT/pins-full.json" ] && [ -f "$OUT/pins-first-pair.json" ] || { echo STOP pins_not_supplied; exit 2; }
cp "$OUT/pins-full.json" "$ROOT/pins-full.json"
cp "$OUT/pins-first-pair.json" "$ROOT/pins-first-pair.json"
sha256sum pins-full.json pins-first-pair.json
export PYTHONPATH="$ALIAS/src:$HARNESS/src:$ALIAS/clientdeps:$PYDEPS"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONDONTWRITEBYTECODE=1
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ALIAS/roster.json" --pins "$ALIAS/pins-full.json" --dry-run > "$OUT/dryrun_full.json" 2> "$OUT/dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ALIAS/roster.json" --pins "$ALIAS/pins-first-pair.json" --dry-run > "$OUT/dryrun_first.json" 2> "$OUT/dryrun_first.err"
cp "$OUT/dryrun_full.json" "$OUT/dryrun_first.json" "$OUT/prep/evidence/"
A4_ROOT="$ALIAS" A4_CODE_COMMIT="$EXPECT" A4_PREP_DIR="$OUT/prep" "$PY" -B "$BUNDLE/prep_checks_30.py" > "$OUT/prep_checks.out" 2> "$OUT/prep_checks.err"
"$PY" - "$OUT/prep_checks.out" <<'PY2'
import json,sys
d=json.load(open(sys.argv[1])); print("PREP_OK",d.get("ok"),"errors",d.get("errors"),"checks",len(d.get("checks",{})))
assert d.get("ok") is True and not d.get("errors")
PY2
"$PY" -B "$ROOT/launch_wrapper.py" verify > "$OUT/wrapper_verify_b.json" 2> "$OUT/wrapper_verify_b.err"
cat "$OUT/wrapper_verify_b.json"
sha256sum a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py pins-full.json pins-first-pair.json clientdeps.sha256 scripts/*.sh scripts/*.py roster.json x_model.json donor_counts_by_cell_and_fold.json folds.json observed.json > "$OUT/b_sha256.txt"
grep -v '^SRC_HEAD=' "$OUT/b_sha256.txt" > "$OUT/b_sha256_check.txt"
sha256sum -c "$OUT/b_sha256_check.txt" > "$OUT/digests_check.txt"
cat "$OUT/digests_check.txt"
find "$ALIAS" -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$OUT/root_entries.txt"
cat "$OUT/root_entries.txt"
echo "B_UPDATE_DONE"
