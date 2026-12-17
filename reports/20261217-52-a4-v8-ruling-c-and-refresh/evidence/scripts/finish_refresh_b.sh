#!/bin/bash
set -euo pipefail
OUT=/var/tmp/pbc-20261217-52-refresh-b1
ROOT=/work/dwong/pbc-20261217-39-a4/campaign-copy
ALIAS=/var/tmp/pbc-20261217-39-a4
PY=/home/dwong/anaconda3/bin/python3
NEW=61499926743081aa83d500a1870dc566721a8db9
[ "$(hostname -s)" = "deepthought" ] || { echo STOP wrong_host; exit 2; }
[ -L "$ALIAS" ] && [ "$(readlink -f "$ALIAS")" = "$ROOT" ] || { echo STOP alias_mismatch; exit 2; }
cd "$ROOT"
echo "FINISH_B_START $(date -u +%FT%TZ)"
"$PY" -B "$ROOT/launch_wrapper.py" verify > "$OUT/wrapper_verify_b.json" 2> "$OUT/wrapper_verify_b.err"
echo "WRAPPER_RC=0"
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
mkdir -p "${ROOT}-add8-prep-allocation-scope-records"
mv "$ROOT"/lease-records/* "${ROOT}-add8-prep-allocation-scope-records"/
rmdir "$ROOT/lease-records"
find "$ALIAS" -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$OUT/root_entries_after_cleanup.txt"
cat "$OUT/root_entries_after_cleanup.txt"
echo "FINISH_B_DONE $(date -u +%FT%TZ)"
