#!/bin/bash
set -euo pipefail
OUT=/var/tmp/pbc-20261217-48-v8refresh-b3
ROOT=/work/dwong/pbc-20261217-39-a4/campaign-copy
ALIAS=/var/tmp/pbc-20261217-39-a4
BUNDLE=/tmp/pbc-20261217-48-final-bundle-a7
NEW=fd94713181fc3f564bd269bd7fd29ee731fe45cd
PY=/home/dwong/anaconda3/bin/python3
HARNESS=/ceph/dwong/pbc-20261216-16-a4/harness
PYDEPS=/ceph/dwong/pbc-20261216-16-a4/pydeps
mkdir -p "$OUT/prep/evidence" "$OUT/prep/tmp"
cd "$ROOT"
echo "HOST=$(hostname -s) START=$(date -u +%FT%TZ)"
[ "$(hostname -s)" = "deepthought" ] || { echo STOP wrong_host; exit 2; }
[ -L "$ALIAS" ] && [ "$(readlink -f "$ALIAS")" = "$ROOT" ] || { echo STOP alias_mismatch; exit 2; }
[ "$(git -C src rev-parse HEAD)" = "$NEW" ] || { echo STOP src_head; exit 2; }
test -z "$(git -C src status --porcelain --untracked-files=all)" || { echo STOP src_dirty; exit 2; }
sha256sum pins-full.json pins-first-pair.json > "$OUT/pins_sha256.txt"
cat "$OUT/pins_sha256.txt"
sha256sum a4_job.py lease_runner.py scripts/allocation_common.py scripts/allocation_scope.py scripts/resume_after_stop.sh scripts/start_continuation.sh scripts/start_first_pair.sh scripts/start_services.sh scripts/stop_services.sh > "$OUT/new_sha256.txt"
cat "$OUT/new_sha256.txt"
"$PY" - "$OUT/pins_sha256.txt" "$OUT/new_sha256.txt" <<'PY2'
import sys
pins=dict(line.split()[::-1] for line in open(sys.argv[1]))
assert pins["pins-full.json"]=="6413e2ba60723f45d3fde395db64930859f517a3cdc904bd569bfffb55fd8475", pins
assert pins["pins-first-pair.json"]=="62f5bccafc84de4b3f979cc86ff913119b0ff2e304dc1b5bd0d8877f19bb56f3", pins
want={"a4_job.py":"caf3b225ddfe3e5e92defa5f21cb7f548dcf5291a2970e084c233c4995d660c0",
"lease_runner.py":"e0d2d82fb537584fc1d78bd1dca65afcbd4e89591b94935bfb4c083eeb6a4596",
"scripts/allocation_common.py":"f8ae208679e50c0b20a92b2e58cfff4eb92ac4419447b1a7a1855488d94a932c",
"scripts/allocation_scope.py":"abbe5a76b8f39e0f0d0e8b4ff782bb19eb61370082c7eeddfd5c6f820b5b8f78",
"scripts/resume_after_stop.sh":"0dfb634b6e5fb2cfc205c86375af881f24755dddf34fac0dcff2d4aa1fae2d69",
"scripts/start_continuation.sh":"12f30e736b08211756f3a0e487ca8cad5f08fb3f426b69454dc944b60ecc78e3",
"scripts/start_first_pair.sh":"f72511a45dc055367ee95c91a65c8726d837782a7acdb516cc758547f3f55b51",
"scripts/start_services.sh":"f8f190c168fb2a30620bc8272e1b781b3f0ae7945a7947869259926b12a4bc41",
"scripts/stop_services.sh":"2c16cde71d29e7d61b97f33bca3eca9cefd37e28fc368bf8464cfd6902ce712c"}
got=dict(line.split()[::-1] for line in open(sys.argv[2]))
for k,v in want.items(): assert got[k]==v, (k,got.get(k),v)
print("NEW_FILES_OK", len(want))
PY2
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
echo "B_REFRESH_CHECKS_DONE"
