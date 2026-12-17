#!/bin/bash
set -euo pipefail
EXPECT=0792d6e6966140ab89849554e299e3f908c8e272
STAGE=/dev/shm/pbc-20261217-39-staging
BUNDLE=/tmp/pbc-20261217-39-bundle-v4
OUT=/tmp/pbc-20261217-39-stage-rehearsal-a2
BASE=/tmp/pbc-20261217-39-rehearsal-v4-a2
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) START host=$(hostname -s) expect=$EXPECT"
fatal() { echo "STOP: $*" >&2; exit 1; }
[ -d "$STAGE/src" ] || fatal "missing staging $STAGE"
[ -d "$BUNDLE" ] || fatal "missing bundle $BUNDLE"
[ ! -e "$BASE" ] || fatal "rehearsal base exists $BASE"
echo "== 1. update staging scripts and src =="
cp "$BUNDLE/stage30/a4_job.py" "$BUNDLE/stage30/a4_start_check.py" "$BUNDLE/stage30/lease_runner.py" "$BUNDLE/stage30/launch_wrapper.py" "$STAGE/"
for f in "$BUNDLE"/stage30/scripts/*; do cp "$f" "$STAGE/scripts/$(basename "$f")"; done
chmod 755 "$STAGE/a4_job.py" "$STAGE/a4_start_check.py" "$STAGE/lease_runner.py" "$STAGE/launch_wrapper.py" "$STAGE"/scripts/*.sh "$STAGE"/scripts/*.py
git -C "$STAGE/src" fetch -q origin refs/heads/main
git -C "$STAGE/src" cat-file -e "$EXPECT^{commit}"
git -C "$STAGE/src" checkout -q --detach --no-overwrite-ignore "$EXPECT"
ACTUAL=$(git -C "$STAGE/src" rev-parse HEAD)
[ "$ACTUAL" = "$EXPECT" ] || fatal "src $ACTUAL != $EXPECT"
[ -z "$(git -C "$STAGE/src" status --porcelain --untracked-files=all)" ] || { git -C "$STAGE/src" status --porcelain --untracked-files=all; fatal "src dirty"; }
echo "src_at=$ACTUAL"
echo "== 2. build pins / dryruns / prep on staging =="
A4_CODE_COMMIT="$EXPECT" "$PY" -B "$BUNDLE/build_pins_l26.py" "$STAGE" > "$OUT/staging_build_pins.json" 2> "$OUT/staging_build_pins.err"
cat "$OUT/staging_build_pins.json"
export PYTHONPATH="$STAGE/src:$HARNESS/src:$STAGE/clientdeps:$PYDEPS"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONDONTWRITEBYTECODE=1
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$STAGE/roster.json" --pins "$STAGE/pins-full.json" --dry-run > "$OUT/staging_dryrun_full.json" 2> "$OUT/staging_dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$STAGE/roster.json" --pins "$STAGE/pins-first-pair.json" --dry-run > "$OUT/staging_dryrun_first.json" 2> "$OUT/staging_dryrun_first.err"
PREP="$OUT/staging_prep"; mkdir -p "$PREP/evidence" "$PREP/tmp"
cp "$OUT/staging_dryrun_full.json" "$PREP/evidence/dryrun_full.json"
cp "$OUT/staging_dryrun_first.json" "$PREP/evidence/dryrun_first.json"
A4_ROOT="$STAGE" A4_CODE_COMMIT="$EXPECT" A4_PREP_DIR="$PREP" "$PY" -B "$BUNDLE/prep_checks_30.py" > "$OUT/staging_prep_checks.out" 2> "$OUT/staging_prep_checks.err"
"$PY" - "$OUT/staging_prep_checks.out" <<'PY2'
import json,sys
d=json.load(open(sys.argv[1])); print("staging_prep_ok",d.get("ok"),"errors",d.get("errors"),"checks",len(d.get("checks",{})))
assert d.get("ok") is True and not d.get("errors")
PY2
echo "== 3. full scripted rehearsal =="
export A4_TEST_REAL_ROOT="$STAGE"
bash "$BUNDLE/run_scripted_30.sh" "$BASE" "$BUNDLE"
"$PY" - "$BASE/result.json" "$EXPECT" <<'PY2'
import json,sys
d=json.load(open(sys.argv[1]))
print("rehearsal_ok",d.get("ok"),"failures",d.get("failures"),"code",d.get("code_commit"),"checks",len(d.get("checks",{})))
print("parts",json.dumps(d.get("rehearsal_parts",{}).get("real_manager_and_client_loopback",{}).get("http_status_counts"),sort_keys=True))
assert d.get("ok") is True and not d.get("failures") and d.get("code_commit")==sys.argv[2]
PY2
mkdir -p "$OUT/rehearsal"
cp "$BASE/result.json" "$OUT/rehearsal/result.json"
cp "$BASE/run.log" "$OUT/rehearsal/run.log"
cp "$BASE/root/shim_usage.jsonl" "$OUT/rehearsal/shim_usage.jsonl" 2>/dev/null || true
cp "$BASE/proposer_requests.log" "$OUT/rehearsal/proposer_requests.log" 2>/dev/null || true
echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) ALL_DONE rc=0"
