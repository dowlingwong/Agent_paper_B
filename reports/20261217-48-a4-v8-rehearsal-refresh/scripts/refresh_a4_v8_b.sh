#!/bin/bash
set -euo pipefail
[ "$#" -eq 5 ] || { echo "usage: $0 NEW_COMMIT OUT_DIR BUNDLE_DIR PINS_FULL_IN PINS_FIRST_IN" >&2; exit 64; }
NEW="$1"; OUT="$2"; BUNDLE="$3"; PINS_FULL_IN="$4"; PINS_FIRST_IN="$5"
ROOT=/work/dwong/pbc-20261217-39-a4/campaign-copy
ALIAS=/var/tmp/pbc-20261217-39-a4
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
OLD_CODE=37c2a3100ae38a81c36655b3a7821de93fb7aebc
OLD_A4_JOB_PY=c60630f6d0231b4407ccfec779f15bdd4c1640ea99a77cb68d5828084cd5498e
OLD_LEASE_RUNNER_PY=409cd5882d20d9758a2d709ea1bcd3f2bea867c8866b36df90e9ff92c6300b26
OLD_SCRIPTS_ALLOCATION_COMMON_PY=08ec6b13503c697dbfc73a06ed883e9e4f34b85fc4082309c21493fd5013cc35
OLD_SCRIPTS_RESUME_AFTER_STOP_SH=c3301d0296ef0866bdcdca2c0a2e87980862d0a72bb360cf5e20d34f4b90de70
OLD_SCRIPTS_START_CONTINUATION_SH=6f05862ce90fafc9bcc1c388dc484fa5e0dd703928691e4b9bc6a19e978d7f00
OLD_SCRIPTS_START_FIRST_PAIR_SH=6ea01ab27bcfa834fcedcc16313066a1ff597795846bdf0464e5e29a7b47cd7c
OLD_SCRIPTS_START_SERVICES_SH=e2ce955465237cc03b1f92b4acd81166c91446ea3ab97dd516139bf7e92911b7
OLD_SCRIPTS_STOP_SERVICES_SH=e11039888209eb048f4665849e57f4b42a5b8d8c64ce8b63d619cf6029619dc1
NEW_A4_JOB_PY=caf3b225ddfe3e5e92defa5f21cb7f548dcf5291a2970e084c233c4995d660c0
NEW_LEASE_RUNNER_PY=e0d2d82fb537584fc1d78bd1dca65afcbd4e89591b94935bfb4c083eeb6a4596
NEW_SCRIPTS_ALLOCATION_COMMON_PY=f8ae208679e50c0b20a92b2e58cfff4eb92ac4419447b1a7a1855488d94a932c
NEW_SCRIPTS_ALLOCATION_SCOPE_PY=abbe5a76b8f39e0f0d0e8b4ff782bb19eb61370082c7eeddfd5c6f820b5b8f78
NEW_SCRIPTS_RESUME_AFTER_STOP_SH=0dfb634b6e5fb2cfc205c86375af881f24755dddf34fac0dcff2d4aa1fae2d69
NEW_SCRIPTS_START_CONTINUATION_SH=12f30e736b08211756f3a0e487ca8cad5f08fb3f426b69454dc944b60ecc78e3
NEW_SCRIPTS_START_FIRST_PAIR_SH=f72511a45dc055367ee95c91a65c8726d837782a7acdb516cc758547f3f55b51
NEW_SCRIPTS_START_SERVICES_SH=f8f190c168fb2a30620bc8272e1b781b3f0ae7945a7947869259926b12a4bc41
NEW_SCRIPTS_STOP_SERVICES_SH=2c16cde71d29e7d61b97f33bca3eca9cefd37e28fc368bf8464cfd6902ce712c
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
[ "$(sha256sum a4_job.py | cut -d' ' -f1)" = "$OLD_A4_JOB_PY" ] || { echo "STOP a4_job.py not old" >&2; exit 2; }
[ "$(sha256sum lease_runner.py | cut -d' ' -f1)" = "$OLD_LEASE_RUNNER_PY" ] || { echo "STOP lease_runner.py not old" >&2; exit 2; }
[ "$(sha256sum scripts/allocation_common.py | cut -d' ' -f1)" = "$OLD_SCRIPTS_ALLOCATION_COMMON_PY" ] || { echo "STOP scripts/allocation_common.py not old" >&2; exit 2; }
[ "$(sha256sum scripts/resume_after_stop.sh | cut -d' ' -f1)" = "$OLD_SCRIPTS_RESUME_AFTER_STOP_SH" ] || { echo "STOP scripts/resume_after_stop.sh not old" >&2; exit 2; }
[ "$(sha256sum scripts/start_continuation.sh | cut -d' ' -f1)" = "$OLD_SCRIPTS_START_CONTINUATION_SH" ] || { echo "STOP scripts/start_continuation.sh not old" >&2; exit 2; }
[ "$(sha256sum scripts/start_first_pair.sh | cut -d' ' -f1)" = "$OLD_SCRIPTS_START_FIRST_PAIR_SH" ] || { echo "STOP scripts/start_first_pair.sh not old" >&2; exit 2; }
[ "$(sha256sum scripts/start_services.sh | cut -d' ' -f1)" = "$OLD_SCRIPTS_START_SERVICES_SH" ] || { echo "STOP scripts/start_services.sh not old" >&2; exit 2; }
[ "$(sha256sum scripts/stop_services.sh | cut -d' ' -f1)" = "$OLD_SCRIPTS_STOP_SERVICES_SH" ] || { echo "STOP scripts/stop_services.sh not old" >&2; exit 2; }
[ ! -e scripts/allocation_scope.py ] || { echo "STOP allocation_scope.py already exists" >&2; exit 2; }
[ "$(git -C src rev-parse HEAD)" = "$OLD_CODE" ] || { echo "STOP src not at old code $OLD_CODE" >&2; exit 2; }
[ -z "$(git -C src status --porcelain --untracked-files=all)" ] || { echo "STOP src not clean" >&2; exit 2; }
mkdir -p "$OUT/old/scripts"
cp -p a4_job.py "$OUT/old/a4_job.py"
cp -p lease_runner.py "$OUT/old/lease_runner.py"
cp -p scripts/allocation_common.py "$OUT/old/scripts/allocation_common.py"
cp -p scripts/resume_after_stop.sh "$OUT/old/scripts/resume_after_stop.sh"
cp -p scripts/start_continuation.sh "$OUT/old/scripts/start_continuation.sh"
cp -p scripts/start_first_pair.sh "$OUT/old/scripts/start_first_pair.sh"
cp -p scripts/start_services.sh "$OUT/old/scripts/start_services.sh"
cp -p scripts/stop_services.sh "$OUT/old/scripts/stop_services.sh"
cp -p pins-full.json "$OUT/old/pins-full.prev.json"
cp -p pins-first-pair.json "$OUT/old/pins-first-pair.prev.json"
( cd "$OUT/old" && find . -type f ! -name OLD_SHA256SUMS | sort | xargs sha256sum ) > "$OUT/old/OLD_SHA256SUMS"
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
cp "$BUNDLE/stage30/lease_runner.py" "$ROOT/lease_runner.py"
cp "$BUNDLE/stage30/scripts/allocation_common.py" "$ROOT/scripts/allocation_common.py"
cp "$BUNDLE/stage30/scripts/allocation_scope.py" "$ROOT/scripts/allocation_scope.py"
cp "$BUNDLE/stage30/scripts/resume_after_stop.sh" "$ROOT/scripts/resume_after_stop.sh"
cp "$BUNDLE/stage30/scripts/start_continuation.sh" "$ROOT/scripts/start_continuation.sh"
cp "$BUNDLE/stage30/scripts/start_first_pair.sh" "$ROOT/scripts/start_first_pair.sh"
cp "$BUNDLE/stage30/scripts/start_services.sh" "$ROOT/scripts/start_services.sh"
cp "$BUNDLE/stage30/scripts/stop_services.sh" "$ROOT/scripts/stop_services.sh"
chmod 755 a4_job.py a4_start_check.py lease_runner.py launch_wrapper.py scripts/*.sh scripts/*.py
[ "$(sha256sum a4_job.py | cut -d' ' -f1)" = "$NEW_A4_JOB_PY" ] || { echo STOP new_a4_job_py_hash; exit 2; }
[ "$(sha256sum lease_runner.py | cut -d' ' -f1)" = "$NEW_LEASE_RUNNER_PY" ] || { echo STOP new_lease_runner_py_hash; exit 2; }
[ "$(sha256sum scripts/allocation_common.py | cut -d' ' -f1)" = "$NEW_SCRIPTS_ALLOCATION_COMMON_PY" ] || { echo STOP new_scripts_allocation_common_py_hash; exit 2; }
[ "$(sha256sum scripts/allocation_scope.py | cut -d' ' -f1)" = "$NEW_SCRIPTS_ALLOCATION_SCOPE_PY" ] || { echo STOP new_scripts_allocation_scope_py_hash; exit 2; }
[ "$(sha256sum scripts/resume_after_stop.sh | cut -d' ' -f1)" = "$NEW_SCRIPTS_RESUME_AFTER_STOP_SH" ] || { echo STOP new_scripts_resume_after_stop_sh_hash; exit 2; }
[ "$(sha256sum scripts/start_continuation.sh | cut -d' ' -f1)" = "$NEW_SCRIPTS_START_CONTINUATION_SH" ] || { echo STOP new_scripts_start_continuation_sh_hash; exit 2; }
[ "$(sha256sum scripts/start_first_pair.sh | cut -d' ' -f1)" = "$NEW_SCRIPTS_START_FIRST_PAIR_SH" ] || { echo STOP new_scripts_start_first_pair_sh_hash; exit 2; }
[ "$(sha256sum scripts/start_services.sh | cut -d' ' -f1)" = "$NEW_SCRIPTS_START_SERVICES_SH" ] || { echo STOP new_scripts_start_services_sh_hash; exit 2; }
[ "$(sha256sum scripts/stop_services.sh | cut -d' ' -f1)" = "$NEW_SCRIPTS_STOP_SERVICES_SH" ] || { echo STOP new_scripts_stop_services_sh_hash; exit 2; }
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
