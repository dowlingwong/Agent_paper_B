#!/bin/bash
set -euo pipefail
NAME=pbc-20261217-27-final-deploy-a1
OUT=/tmp/pbc-20261217-27-final-deploy-a1
SOURCE_BUNDLE=/tmp/pbc-20261217-27-l26-bundle
BUNDLE=/tmp/pbc-20261217-27-final-bundle
STAGE=/dev/shm/pbc-20261217-27-staging-final
OLD_STAGE=/dev/shm/pbc-20261217-27-staging-a4
REAL=/work/dwong/pbc-20261216-19-a4
BASE=/tmp/pbc-20261217-27-rehearsal-final
EXPECT=1f57819631e07cd12033944f55b080d846f3c295
BRANCH=coord-20261217-28-pair-check
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
GEMMA_BUNDLE=/tmp/pbc-20261217-27-gemma-bundle
export PYTHONDONTWRITEBYTECODE=1
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START host=$(hostname) name=$NAME expect=$EXPECT"
fatal() { echo "STOP: $*" >&2; exit 1; }
for p in "$OLD_STAGE" "$SOURCE_BUNDLE" "$REAL/src" "$GEMMA_BUNDLE"; do
  [ -e "$p" ] || fatal "missing prerequisite $p"
done
[ ! -e "$STAGE" ] || fatal "staging final already exists: $STAGE"
[ ! -e "$BASE" ] || fatal "rehearsal final already exists: $BASE"
[ ! -e "$BUNDLE" ] || fatal "final bundle already exists: $BUNDLE"
cp -a "$SOURCE_BUNDLE" "$BUNDLE"
echo "== 1. build final staging root at $EXPECT =="
cp -a "$OLD_STAGE" "$STAGE"
cp "$BUNDLE/stage26/a4_job.py" "$STAGE/a4_job.py"
cp "$BUNDLE/stage26/a4_start_check.py" "$STAGE/a4_start_check.py"
cp "$BUNDLE/stage26/lease_runner.py" "$STAGE/lease_runner.py"
for f in "$BUNDLE"/stage26/scripts/*; do cp "$f" "$STAGE/scripts/$(basename "$f")"; done
for f in "$STAGE"/scripts/*.sh; do sed -i "s|$REAL|$STAGE|g" "$f"; done
chmod 755 "$STAGE/a4_job.py" "$STAGE/a4_start_check.py" "$STAGE/lease_runner.py" "$STAGE"/scripts/*.sh "$STAGE"/scripts/*.py
git -C "$STAGE/src" fetch -q --depth 1 origin "refs/heads/$BRANCH"
git -C "$STAGE/src" cat-file -e "$EXPECT^{commit}"
git -C "$STAGE/src" checkout -q --detach --no-overwrite-ignore "$EXPECT"
ACTUAL=$(git -C "$STAGE/src" rev-parse HEAD)
[ "$ACTUAL" = "$EXPECT" ] || fatal "staging src $ACTUAL != $EXPECT"
[ -z "$(git -C "$STAGE/src" status --porcelain --untracked-files=all)" ] || fatal "staging src dirty"
echo "staging_src_at=$ACTUAL"
A4_CODE_COMMIT="$EXPECT" "$PY" -B "$BUNDLE/build_pins_l26.py" "$STAGE" > "$OUT/staging_build_pins.json" 2> "$OUT/staging_build_pins.err"
cat "$OUT/staging_build_pins.json"
export PYTHONPATH="$STAGE/src:$HARNESS/src:$PYDEPS"
export AR_HARNESS_ROOT="$HARNESS"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$STAGE/roster.json" --pins "$STAGE/pins-full.json" --dry-run > "$OUT/staging_dryrun_full.json" 2> "$OUT/staging_dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$STAGE/roster.json" --pins "$STAGE/pins-first-pair.json" --dry-run > "$OUT/staging_dryrun_first.json" 2> "$OUT/staging_dryrun_first.err"
"$PY" -B "$STAGE/a4_start_check.py" --root "$STAGE" --remaining-campaigns 112 --remaining-audit-fits 2240 --receipt "$OUT/staging_start_check_full.json" > "$OUT/staging_start_check_full.out" 2> "$OUT/staging_start_check_full.err"
"$PY" -B "$STAGE/a4_start_check.py" --root "$STAGE" --remaining-campaigns 2 --remaining-audit-fits 40 --receipt "$OUT/staging_start_check_first.json" > "$OUT/staging_start_check_first.out" 2> "$OUT/staging_start_check_first.err"
mkdir -p "$OUT/staging_prep/evidence" "$OUT/staging_prep/tmp"
cp "$OUT/staging_dryrun_full.json" "$OUT/staging_prep/evidence/dryrun_full.json"
cp "$OUT/staging_dryrun_first.json" "$OUT/staging_prep/evidence/dryrun_first.json"
A4_PREP_DIR="$OUT/staging_prep" A4_ROOT="$STAGE" A4_CODE_COMMIT="$EXPECT" "$PY" -B "$BUNDLE/prep_checks_l26.py" > "$OUT/staging_prep_checks.out" 2> "$OUT/staging_prep_checks.err"
"$PY" - "$OUT/staging_prep_checks.out" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print("staging_prep_ok", d.get("ok"), "errors", d.get("errors"))
assert d.get("ok") is True and not d.get("errors")
PY
echo "== 2. scripted rehearsal on final code =="
export A4_TEST_REAL_ROOT="$STAGE"
"$BUNDLE/run_scripted_l26.sh" "$BASE" "$BUNDLE"
"$PY" - "$BASE/result.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print("rehearsal_ok", d.get("ok"), "failures", d.get("failures"), "code", d.get("code_commit"), "checks", len(d.get("checks",{})))
assert d.get("ok") is True and not d.get("failures") and d.get("code_commit")=="1f57819631e07cd12033944f55b080d846f3c295"
PY
echo "== 3. real Gemma-ledger pair check on final code =="
mkdir -p "$OUT/gemma_pair_final"
"$PY" -B "$GEMMA_BUNDLE/run_pair_check_real_gemma_l26.py" "$STAGE/src" "$GEMMA_BUNDLE/gemma_fixtures" "$OUT/gemma_pair_final" > "$OUT/gemma_pair_final.out" 2> "$OUT/gemma_pair_final.err"
cat "$OUT/gemma_pair_final.out"
"$PY" - "$OUT/gemma_pair_final/result.json" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
assert d.get("fixtures") and all(v.get("status")=="pass" for v in d["fixtures"].values())
print("gemma_statuses", {k:v.get("status") for k,v in d["fixtures"].items()})
PY
echo "== 4. deploy to real root $REAL =="
[ -z "$(git -C "$REAL/src" status --porcelain --untracked-files=all)" ] || fatal "real src dirty before deploy"
OLD_SRC_HEAD=$(git -C "$REAL/src" rev-parse HEAD)
echo "$OLD_SRC_HEAD" > "$OUT/old_src_head.txt"
: > "$OUT/old_root_sha256.txt"
ARCHIVE="$REAL/_superseded"
for f in "$REAL"/a4_job.py "$REAL"/a4_start_check.py "$REAL"/lease_runner.py "$REAL"/pins-full.json "$REAL"/pins-first-pair.json "$REAL"/scripts/*.sh "$REAL"/scripts/*.py; do
  [ -f "$f" ] || continue
  sha=$(sha256sum "$f" | awk '{print $1}')
  rel="${f#$REAL/}"
  mkdir -p "$ARCHIVE/$sha/$(dirname "$rel")"
  if [ ! -e "$ARCHIVE/$sha/$rel" ]; then cp -p "$f" "$ARCHIVE/$sha/$rel"; fi
  printf '%s  %s\n' "$sha" "$f" >> "$OUT/old_root_sha256.txt"
done
sort -o "$OUT/old_root_sha256.txt" "$OUT/old_root_sha256.txt"
git -C "$REAL/src" fetch -q origin "refs/heads/$BRANCH"
git -C "$REAL/src" cat-file -e "$EXPECT^{commit}"
git -C "$REAL/src" checkout -q --detach --no-overwrite-ignore "$EXPECT"
ACTUAL=$(git -C "$REAL/src" rev-parse HEAD)
[ "$ACTUAL" = "$EXPECT" ] || fatal "real src $ACTUAL != $EXPECT"
[ -z "$(git -C "$REAL/src" status --porcelain --untracked-files=all)" ] || fatal "real src dirty after checkout"
echo "real_src_at=$ACTUAL old=$OLD_SRC_HEAD"
cp "$BUNDLE/stage26/a4_job.py" "$REAL/a4_job.py"
cp "$BUNDLE/stage26/a4_start_check.py" "$REAL/a4_start_check.py"
cp "$BUNDLE/stage26/lease_runner.py" "$REAL/lease_runner.py"
for f in "$BUNDLE"/stage26/scripts/*; do cp "$f" "$REAL/scripts/$(basename "$f")"; done
chmod 755 "$REAL/a4_job.py" "$REAL/a4_start_check.py" "$REAL/lease_runner.py" "$REAL"/scripts/*.sh "$REAL"/scripts/*.py
A4_CODE_COMMIT="$EXPECT" "$PY" -B "$BUNDLE/build_pins_l26.py" "$REAL" > "$OUT/final_build_pins.json" 2> "$OUT/final_build_pins.err"
cat "$OUT/final_build_pins.json"
export PYTHONPATH="$REAL/src:$HARNESS/src:$PYDEPS"
export AR_HARNESS_ROOT="$HARNESS"
mkdir -p "$OUT/real_prep/evidence" "$OUT/real_prep/tmp"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$REAL/roster.json" --pins "$REAL/pins-full.json" --dry-run > "$OUT/real_prep/evidence/dryrun_full.json" 2> "$OUT/real_dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$REAL/roster.json" --pins "$REAL/pins-first-pair.json" --dry-run > "$OUT/real_prep/evidence/dryrun_first.json" 2> "$OUT/real_dryrun_first.err"
cp "$OUT/real_prep/evidence/dryrun_full.json" "$OUT/real_dryrun_full.json"
cp "$OUT/real_prep/evidence/dryrun_first.json" "$OUT/real_dryrun_first.json"
"$PY" -B "$REAL/a4_start_check.py" --root "$REAL" --remaining-campaigns 112 --remaining-audit-fits 2240 --receipt "$OUT/real_start_check_full.json" > "$OUT/real_start_check_full.out" 2> "$OUT/real_start_check_full.err"
"$PY" -B "$REAL/a4_start_check.py" --root "$REAL" --remaining-campaigns 2 --remaining-audit-fits 40 --receipt "$OUT/real_start_check_first.json" > "$OUT/real_start_check_first.out" 2> "$OUT/real_start_check_first.err"
A4_PREP_DIR="$OUT/real_prep" A4_ROOT="$REAL" A4_CODE_COMMIT="$EXPECT" "$PY" -B "$BUNDLE/prep_checks_l26.py" > "$OUT/real_prep_checks.out" 2> "$OUT/real_prep_checks.err"
"$PY" - "$OUT/real_prep_checks.out" <<'PY'
import json,sys
d=json.load(open(sys.argv[1]))
print("real_prep_ok", d.get("ok"), "errors", d.get("errors"))
assert d.get("ok") is True and not d.get("errors")
PY
[ -z "$(git -C "$REAL/src" status --porcelain --untracked-files=all)" ] || fatal "real src dirty after prep"
for d in batch-output audit start-checks lease-records r1_locks summary.json publication-list.json forecast-digests.json; do
  [ ! -e "$REAL/$d" ] || fatal "unexpected root state $REAL/$d"
done
sha256sum "$REAL"/a4_job.py "$REAL"/a4_start_check.py "$REAL"/lease_runner.py "$REAL"/launch_wrapper.py \
  "$REAL"/pins-full.json "$REAL"/pins-first-pair.json "$REAL"/scripts/*.sh "$REAL"/scripts/*.py \
  "$REAL"/roster.json "$REAL"/x_model.json "$REAL"/donor_counts_by_cell_and_fold.json "$REAL"/folds.json \
  "$REAL"/observed.json > "$OUT/final_sha256.txt"
find "$REAL" -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$OUT/final_root_entries.txt"
echo "real_src_head=$ACTUAL" >> "$OUT/final_sha256.txt"
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) ALL_DONE rc=0" | tee "$OUT/status.log"
