#!/bin/bash
set -euo pipefail
[ "$#" -eq 5 ] || { echo "usage: $0 NEW_COMMIT OUT_DIR BUNDLE_DIR PINS_FULL_IN PINS_FIRST_IN" >&2; exit 64; }
NEW="$1"; OUT="$2"; BUNDLE="$3"; PINS_FULL_IN="$4"; PINS_FIRST_IN="$5"
ROOT=/work/dwong/pbc-20261217-39-a4/campaign-copy
ALIAS=/var/tmp/pbc-20261217-39-a4
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
OLD_CODE=137dadabdb5e2ea91712a35143f444ee1f440932
OLD_A4=a205eccd7506fa9da038ec6710713cdc0708567e5a69602b1639d4c302fe6489
OLD_COMMON=0184f55535530a5b96cab472d06fa41b5516bf688812906ad70c6dc8ec63474f
OLD_BACKSTOP=2d38ca28e82d68b82f4a9bc929faa9ee2a36d9ebf7ba049005189401015489ef
OLD_WATCHDOG=9316b152bf81a5f7587b7068a64f7531eebbba7e789a6cbf0b56b5f9d30e1d61
NEW_A4=c60630f6d0231b4407ccfec779f15bdd4c1640ea99a77cb68d5828084cd5498e
NEW_COMMON=08ec6b13503c697dbfc73a06ed883e9e4f34b85fc4082309c21493fd5013cc35
NEW_BACKSTOP=ac36b7a4ed67fda2544a0185eae90e212c6734e447d73fad7bcbe06755236872
NEW_WATCHDOG=f04ae85caf7398b29448134c213513c9e65e82d5a64e6e998d41fc45e83294b1
mkdir -p "$OUT/prep/evidence" "$OUT/prep/tmp" "$OUT/old"
cd "$ROOT"
echo "HOST=$(hostname -s) START=$(date -u +%FT%TZ)"
[ "$(hostname -s)" = "deepthought" ] || { echo STOP wrong_host; exit 2; }
[ -L "$ALIAS" ] && [ "$(readlink -f "$ALIAS")" = "$ROOT" ] || { echo STOP alias_mismatch; exit 2; }
case "$NEW" in (*[!0-9a-f]*|"") echo "STOP: NEW_COMMIT is not lowercase hex" >&2; exit 2;; esac
[ "${#NEW}" -eq 40 ] || { echo "STOP: NEW_COMMIT is not a full SHA" >&2; exit 2; }
for d in batch-output audit start-checks lease-records service-records service-logs r1_locks; do
  test ! -e "$ROOT/$d" || { echo "STOP pre-existing $d"; exit 2; }
done
for f in forecast-digests.json summary.json publication-list.json; do
  test ! -e "$ROOT/$f" || { echo "STOP pre-existing $f"; exit 2; }
done
[ "$(sha256sum a4_job.py | cut -d' ' -f1)" = "$OLD_A4" ] || { echo "STOP a4_job not old" >&2; exit 2; }
[ "$(sha256sum scripts/allocation_common.py | cut -d' ' -f1)" = "$OLD_COMMON" ] || { echo "STOP allocation_common not old" >&2; exit 2; }
[ "$(sha256sum scripts/allocation_backstop.py | cut -d' ' -f1)" = "$OLD_BACKSTOP" ] || { echo "STOP allocation_backstop not old" >&2; exit 2; }
[ "$(sha256sum scripts/pair_hours_watchdog.py | cut -d' ' -f1)" = "$OLD_WATCHDOG" ] || { echo "STOP pair_hours_watchdog not old" >&2; exit 2; }
[ "$(git -C src rev-parse HEAD)" = "$OLD_CODE" ] || { echo "STOP src not at old code $OLD_CODE" >&2; exit 2; }
[ -z "$(git -C src status --porcelain --untracked-files=all)" ] || { echo "STOP src not clean" >&2; exit 2; }
cp -p a4_job.py scripts/allocation_common.py scripts/allocation_backstop.py scripts/pair_hours_watchdog.py "$OUT/old/"
cp -p pins-full.json "$OUT/old/pins-full.prev.json"
cp -p pins-first-pair.json "$OUT/old/pins-first-pair.prev.json"
sha256sum "$OUT"/old/* > "$OUT/old/OLD_SHA256SUMS"
test -f "$PINS_FULL_IN" && test -f "$PINS_FIRST_IN" || { echo STOP pins_not_supplied; exit 2; }
echo "FETCH_MAIN"
git -C src fetch -q origin refs/heads/main
MAIN="$(git -C src rev-parse FETCH_HEAD)"
git -C src cat-file -e "$NEW^{commit}"
git -C src merge-base --is-ancestor "$NEW" "$MAIN" || { echo "STOP: $NEW is not contained in fetched origin/main $MAIN" >&2; exit 2; }
echo "MAIN=$MAIN NEW=$NEW"
git -C src checkout -q --detach --no-overwrite-ignore "$NEW"
test "$(git -C src rev-parse HEAD)" = "$NEW"
test -z "$(git -C src status --porcelain --untracked-files=all)"
cp "$BUNDLE/stage30/a4_job.py" "$ROOT/a4_job.py"
cp "$BUNDLE/stage30/scripts/allocation_common.py" "$ROOT/scripts/allocation_common.py"
cp "$BUNDLE/stage30/scripts/allocation_backstop.py" "$ROOT/scripts/allocation_backstop.py"
cp "$BUNDLE/stage30/scripts/pair_hours_watchdog.py" "$ROOT/scripts/pair_hours_watchdog.py"
chmod 755 a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py scripts/*.sh scripts/*.py
[ "$(sha256sum a4_job.py | cut -d' ' -f1)" = "$NEW_A4" ] || { echo STOP new_a4_hash; exit 2; }
[ "$(sha256sum scripts/allocation_common.py | cut -d' ' -f1)" = "$NEW_COMMON" ] || { echo STOP new_common_hash; exit 2; }
[ "$(sha256sum scripts/allocation_backstop.py | cut -d' ' -f1)" = "$NEW_BACKSTOP" ] || { echo STOP new_backstop_hash; exit 2; }
[ "$(sha256sum scripts/pair_hours_watchdog.py | cut -d' ' -f1)" = "$NEW_WATCHDOG" ] || { echo STOP new_watchdog_hash; exit 2; }
cp "$PINS_FULL_IN" "$ROOT/pins-full.json"
cp "$PINS_FIRST_IN" "$ROOT/pins-first-pair.json"
sha256sum pins-full.json pins-first-pair.json > "$OUT/pins_sha256.txt"
cat "$OUT/pins_sha256.txt"
"$PY" -B "$BUNDLE/check_pin_diff.py" \
  "$OUT/old/pins-full.prev.json" "$OUT/old/pins-first-pair.prev.json" \
  "$ROOT/pins-full.json" "$ROOT/pins-first-pair.json" "$NEW" "$OUT/pin_diff.json" > "$OUT/pin_diff.out"
export PYTHONPATH="$ALIAS/src:$HARNESS/src:$ALIAS/clientdeps:$PYDEPS"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONDONTWRITEBYTECODE=1
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ALIAS/roster.json" --pins "$ALIAS/pins-full.json" --dry-run > "$OUT/dryrun_full.json" 2> "$OUT/dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ALIAS/roster.json" --pins "$ALIAS/pins-first-pair.json" --dry-run > "$OUT/dryrun_first.json" 2> "$OUT/dryrun_first.err"
cp "$OUT/dryrun_full.json" "$OUT/dryrun_first.json" "$OUT/prep/evidence/"
A4_ROOT="$ALIAS" A4_CODE_COMMIT="$NEW" A4_PREP_DIR="$OUT/prep" "$PY" -B "$BUNDLE/prep_checks_42_b.py" > "$OUT/prep_checks.out" 2> "$OUT/prep_checks.err"
"$PY" - "$OUT/prep_checks.out" <<'PY2'
import json,sys
d=json.load(open(sys.argv[1])); print("PREP_OK",d.get("ok"),"errors",d.get("errors"),"checks",len(d.get("checks",{})))
assert d.get("ok") is True and not d.get("errors")
PY2
"$PY" -B "$ROOT/launch_wrapper.py" verify > "$OUT/wrapper_verify_b.json" 2> "$OUT/wrapper_verify_b.err"
cat "$OUT/wrapper_verify_b.json"
sha256sum a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py pins-full.json pins-first-pair.json clientdeps.sha256 scripts/*.sh scripts/*.py roster.json x_model.json donor_counts_by_cell_and_fold.json folds.json observed.json > "$OUT/final_sha256.txt"
echo "SRC_HEAD=$(git -C src rev-parse HEAD)" >> "$OUT/final_sha256.txt"
grep -v '^SRC_HEAD=' "$OUT/final_sha256.txt" > "$OUT/final_sha256_check.txt"
(cd "$ROOT" && sha256sum -c "$OUT/final_sha256_check.txt") > "$OUT/digests_check.txt"
tail -5 "$OUT/digests_check.txt"
"$PY" - "$OUT/dryrun_full.json" "$OUT/dryrun_first.json" "$OUT" <<'PY2'
import json,sys
from pathlib import Path
out=Path(sys.argv[3])
for name,path in (("full",sys.argv[1]),("first_pair",sys.argv[2])):
    d=json.loads(Path(path).read_text())
    rows=[{"order":m["order"],"campaign_id":m["campaign_id"],"arm":m["arm"],"manifest_sha256":m["manifest_sha256"]} for m in d["manifests"]]
    (out/f"manifest_digests_{name}.json").write_text(json.dumps(rows,indent=1,sort_keys=True)+"\n")
    (out/f"manifest_digests_{name}.txt").write_text("".join(f"{r['order']:03d}\t{r['campaign_id']}:{r['arm']}\t{r['manifest_sha256']}\n" for r in rows))
print(json.dumps({"full_rows":len(json.loads(Path(sys.argv[1]).read_text())["manifests"]),
                  "first_rows":len(json.loads(Path(sys.argv[2]).read_text())["manifests"])}))
PY2
find "$ALIAS" -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$OUT/root_entries.txt"
cat "$OUT/root_entries.txt"
echo "B_REFRESH_DONE"
