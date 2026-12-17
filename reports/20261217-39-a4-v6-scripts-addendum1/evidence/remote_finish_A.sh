#!/bin/bash
set -euo pipefail
# Host guard first: this script replaces files under the deepthought2 run root.
if [ "$(hostname -s)" != "deepthought2" ]; then
  echo "STOP: remote_finish_A.sh must run on deepthought2, not $(hostname -s)" >&2
  exit 2
fi
A_ROOT=/var/tmp/pbc-20261217-30-a4
BUNDLE=/tmp/pbc-20261217-30-local-bundle
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
OUT=/tmp/pbc-20261217-30-local-deploy
EXPECT=3c7628f38f496c9a232c00dc7ded72be15a2a25e
mkdir -p "$OUT/prep/evidence" "$OUT/prep/tmp"
cd "$A_ROOT"
git -C src checkout -- .
chmod 755 a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py scripts/*.sh scripts/*.py
test "$(git -C src rev-parse HEAD)" = "$EXPECT"
test -z "$(git -C src status --porcelain --untracked-files=all)"
A4_CODE_COMMIT="$EXPECT" "$PY" -B "$BUNDLE/build_pins_l26.py" "$A_ROOT" > "$OUT/build_pins.json" 2> "$OUT/build_pins.err"
cat "$OUT/build_pins.json"
export PYTHONPATH="$A_ROOT/src:$HARNESS/src:$PYDEPS"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONDONTWRITEBYTECODE=1
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$A_ROOT/roster.json" --pins "$A_ROOT/pins-full.json" --dry-run > "$OUT/dryrun_full.json" 2> "$OUT/dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$A_ROOT/roster.json" --pins "$A_ROOT/pins-first-pair.json" --dry-run > "$OUT/dryrun_first.json" 2> "$OUT/dryrun_first.err"
cp "$OUT/dryrun_full.json" "$OUT/prep/evidence/dryrun_full.json"
cp "$OUT/dryrun_first.json" "$OUT/prep/evidence/dryrun_first.json"
A4_ROOT="$A_ROOT" A4_CODE_COMMIT="$EXPECT" A4_PREP_DIR="$OUT/prep" "$PY" -B "$BUNDLE/prep_checks_30.py" > "$OUT/prep_checks.out" 2> "$OUT/prep_checks.err"
"$PY" - "$OUT/prep_checks.out" <<'PY2'
import json,sys
d=json.load(open(sys.argv[1])); print("PREP_OK",d.get("ok"),"errors",d.get("errors"),"checks",len(d.get("checks",{})))
assert d.get("ok") is True and not d.get("errors")
PY2
"$PY" -B "$A_ROOT/launch_wrapper.py" verify > "$OUT/wrapper_verify.json" 2> "$OUT/wrapper_verify.err"
cat "$OUT/wrapper_verify.json"
sha256sum a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py pins-full.json pins-first-pair.json scripts/*.sh scripts/*.py roster.json x_model.json donor_counts_by_cell_and_fold.json folds.json observed.json > "$OUT/final_sha256.txt"
echo "SRC_HEAD=$(git -C src rev-parse HEAD)" >> "$OUT/final_sha256.txt"
find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$OUT/root_entries.txt"
tar -C "$A_ROOT" -cf "$OUT/bfiles.tgz" a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py pins-full.json pins-first-pair.json roster.json x_model.json donor_counts_by_cell_and_fold.json folds.json observed.json scripts
echo REMOTE_FINISH_A_DONE
