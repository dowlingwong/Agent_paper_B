#!/bin/bash
set -euo pipefail
HOST="deepthought"
ROOT="/work/dwong/pbc-20261218-59-a4c/campaign-copy"
ALIAS="/var/tmp/pbc-20261218-59-a4c"
WORK="/var/tmp/pbc-20261218-61-work-b"
PY="/home/dwong/anaconda3/bin/python3"
HARNESS="/ceph/dwong/pbc-20261216-16-a4/harness"
PYDEPS="/ceph/dwong/pbc-20261216-16-a4/pydeps"
export PYTHONDONTWRITEBYTECODE=1
log(){ echo "=== $(date -u +%FT%TZ) $*"; }
cd "$WORK"
log "START host=$(hostname -s)"
[ "$(hostname -s)" = "$HOST" ] || { echo STOP wrong_host; exit 2; }
[ -L "$ALIAS" ] && [ "$(readlink -f "$ALIAS")" = "$ROOT" ] || { echo STOP alias_bad; exit 2; }
[ "$(git -C "$ALIAS/src" rev-parse HEAD)" = "18d745b3a59b97f127e8bbd3045a2fde255e9e91" ] || { echo STOP src_head; exit 2; }
[ -z "$(git -C "$ALIAS/src" status --porcelain --untracked-files=all)" ] || { echo STOP src_dirty; exit 2; }
[ "$(sha256sum "$ALIAS/roster.json" | cut -d' ' -f1)" = "eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49" ] || { echo STOP roster_sha; exit 2; }
[ "$(sha256sum "$WORK/pins-full.final.json" | cut -d' ' -f1)" = "b96c3b1b22563428ca78eba3db06f6b492e5f3c97d3d49d54cff1167f35bfb33" ] || { echo STOP pins_full_sha; exit 2; }
[ "$(sha256sum "$WORK/pins-first-pair.final.json" | cut -d' ' -f1)" = "ef4dabf81329b88269be8149e5e4dcd816ef476294c33d7ac9171d69721ee064" ] || { echo STOP pins_first_sha; exit 2; }
[ ! -e "$ROOT/pins-full.json" ] && [ ! -e "$ROOT/pins-first-pair.json" ] || { echo STOP root_already_has_pins; exit 2; }
( cd "$ALIAS" && find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$WORK/root_entries_before.txt" )
( cd "$ALIAS" && sha256sum a4_job.py a4_start_check.py launch_wrapper.py lease_runner.py roster.json observed.json x_model.json donor_counts_by_cell_and_fold.json folds.json clientdeps.sha256 scripts/*.sh scripts/*.py | sort -k2 > "$WORK/root_sha_before.txt" )

log "BATCH_DRY_RUN_FINAL"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONPATH="$ALIAS/src:$HARNESS/src:$ALIAS/clientdeps:$PYDEPS"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ALIAS/roster.json" --pins "$WORK/pins-full.final.json" --dry-run > "$WORK/dryrun_full.json" 2> "$WORK/dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ALIAS/roster.json" --pins "$WORK/pins-first-pair.final.json" --dry-run > "$WORK/dryrun_first.json" 2> "$WORK/dryrun_first.err"
"$PY" -B - "$ALIAS" "$WORK" <<'PYEOF'
import hashlib, json, sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1]); work=Path(sys.argv[2])
roster=json.load(open(root/'roster.json'))
out={}
for label,fn,expect_n,expect_pins in (('full','dryrun_full.json',987,'pins-full.final.json'),('first','dryrun_first.json',3,'pins-first-pair.final.json')):
    d=json.load(open(work/fn))
    assert d.get('dry_run') is True
    assert d['campaigns']==expect_n==len(d['manifests'])
    assert d['roster_sha256']==roster['roster_sha256']
    pins_sha=hashlib.sha256((work/expect_pins).read_bytes()).hexdigest()
    assert d['pins_sha256']==pins_sha
    arms=Counter(m['arm'] for m in d['manifests'])
    assert set(arms)=={'F','X','L'}
    rows=[{'order':m['order'],'campaign_id':m['campaign_id'],'arm':m['arm'],'manifest_sha256':m['manifest_sha256']} for m in d['manifests']]
    (work/f'manifest_digests_{label}.json').write_text(json.dumps(rows,indent=1,sort_keys=True)+'\n')
    (work/f'manifest_digests_{label}.txt').write_text(''.join(f"{r['order']:03d}\t{r['campaign_id']}:{r['arm']}\t{r['manifest_sha256']}\n" for r in rows))
    out[label]={'campaigns':d['campaigns'],'manifests':len(d['manifests']),
                'arms':dict(sorted(arms.items())),'pins_sha256':pins_sha,
                'roster_sha256':d['roster_sha256'],
                'first_three':rows[:3],
                'manifest_digests_sha256':hashlib.sha256((work/f'manifest_digests_{label}.txt').read_bytes()).hexdigest()}
    if label=='first':
        pins=json.loads((work/expect_pins).read_text())
        got=[f"{r['campaign_id']}:{r['arm']}" for r in rows]
        assert got==pins['first_pair_campaign_ids'], (got,pins['first_pair_campaign_ids'])
json.dump(out,open(work/'dryrun_summary.json','w'),indent=1,sort_keys=True)
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "DRYRUN_OK"

log "START_CHECK_FINAL"
"$ALIAS/a4_start_check.py" --root "$ALIAS" --remaining-campaigns 987 --remaining-audit-fits 13160 --receipt "$WORK/startcheck_full_receipt.json" > "$WORK/startcheck_full.out" 2> "$WORK/startcheck_full.err"
"$ALIAS/a4_start_check.py" --root "$ALIAS" --remaining-campaigns 3 --remaining-audit-fits 40 --receipt "$WORK/startcheck_first_receipt.json" > "$WORK/startcheck_first.out" 2> "$WORK/startcheck_first.err"
"$PY" -B - "$ALIAS" "$WORK" <<'PYEOF'
import json, sys
from pathlib import Path
work=Path(sys.argv[2])
pins=json.load(open(work/'pins-full.final.json'))
first=json.load(open(work/'pins-first-pair.final.json'))
out={}
for label,receipt,doc in (('full','startcheck_full_receipt.json',pins),('first','startcheck_first_receipt.json',first)):
    r=json.load(open(work/receipt))
    proj=doc['storage']['full_projection'] if label=='full' else doc['storage']['first_pair_projection']
    assert r['pass'] is True, r
    assert r['remaining_campaigns']==proj['campaigns']
    assert r['remaining_audit_fits']==proj['audit_fits']
    assert r['remaining_need_bytes']==proj['bytes'] and r['remaining_need_entries']==proj['entries']
    assert r['required_free_bytes']==proj['required_free_bytes_twice']
    assert r['required_free_entries']==proj['required_free_entries_twice']
    out[label]={'pass':r['pass'],'free_bytes':r['free_bytes'],'free_entries':r['free_entries'],
                'required_free_bytes':r['required_free_bytes'],'required_free_entries':r['required_free_entries'],
                'remaining_campaigns':r['remaining_campaigns'],'remaining_audit_fits':r['remaining_audit_fits'],
                'root':str(Path(sys.argv[1]).resolve())}
json.dump(out,open(work/'startcheck_summary.json','w'),indent=1,sort_keys=True)
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "START_CHECK_OK"

log "FINAL_STATE_CHECK"
( cd "$ALIAS" && find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$WORK/root_entries_after.txt" )
( cd "$ALIAS" && sha256sum a4_job.py a4_start_check.py launch_wrapper.py lease_runner.py roster.json observed.json x_model.json donor_counts_by_cell_and_fold.json folds.json clientdeps.sha256 scripts/*.sh scripts/*.py | sort -k2 > "$WORK/root_sha_after.txt" )
diff -u "$WORK/root_entries_before.txt" "$WORK/root_entries_after.txt"
diff -u "$WORK/root_sha_before.txt" "$WORK/root_sha_after.txt"
[ ! -e "$ROOT/pins-full.json" ] && [ ! -e "$ROOT/pins-first-pair.json" ] || { echo STOP pins_installed_illegally; exit 2; }
log "B_DRYRUN_DONE"
