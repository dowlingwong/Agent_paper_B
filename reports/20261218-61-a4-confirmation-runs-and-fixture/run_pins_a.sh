#!/bin/bash
set -euo pipefail
HOST="deepthought2"
ROOT="/var/tmp/pbc-20261218-59-a4c"
WORK="/var/tmp/pbc-20261218-61-work-a"
PY="/home/dwong/anaconda3/bin/python3"
HARNESS="/ceph/dwong/pbc-20261216-16-a4/harness"
PYDEPS="/ceph/dwong/pbc-20261216-16-a4/pydeps"
export PYTHONDONTWRITEBYTECODE=1
log(){ echo "=== $(date -u +%FT%TZ) $*"; }
cd "$WORK"
log "START host=$(hostname -s)"
[ "$(hostname -s)" = "$HOST" ] || { echo STOP wrong_host; exit 2; }
[ -d "$ROOT/src" ] || { echo STOP root_missing; exit 2; }
[ "$(git -C "$ROOT/src" rev-parse HEAD)" = "18d745b3a59b97f127e8bbd3045a2fde255e9e91" ] || { echo STOP src_head; exit 2; }
[ -z "$(git -C "$ROOT/src" status --porcelain --untracked-files=all)" ] || { echo STOP src_dirty; exit 2; }
[ "$(sha256sum "$ROOT/roster.json" | cut -d' ' -f1)" = "eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49" ] || { echo STOP roster_sha; exit 2; }
[ -f "$WORK/environment.final.json" ] && [ -f "$WORK/limits.final.json" ] && [ -f "$WORK/roots.a.final.json" ] || { echo STOP input_missing; exit 2; }
[ ! -e "$WORK/pins-full.final.json" ] && [ ! -e "$WORK/pins-first-pair.final.json" ] || { echo STOP output_exists; exit 2; }
[ ! -e "$ROOT/pins-full.json" ] && [ ! -e "$ROOT/pins-first-pair.json" ] || { echo STOP root_already_has_pins; exit 2; }

# snapshot root key state and entry list before
( cd "$ROOT" && find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$WORK/root_entries_before.txt" )
( cd "$ROOT" && sha256sum a4_job.py a4_start_check.py launch_wrapper.py lease_runner.py roster.json observed.json x_model.json donor_counts_by_cell_and_fold.json folds.json clientdeps.sha256 scripts/*.sh scripts/*.py | sort -k2 > "$WORK/root_sha_before.txt" )

log "PIN_BUILD_FINAL"
( cd "$ROOT/src" && PYTHONPATH="$ROOT/src" "$PY" -B -m r1.c3.a4_pin_builder \
  --roster "$ROOT/roster.json" --environment "$WORK/environment.final.json" \
  --limits "$WORK/limits.final.json" --roots "$WORK/roots.a.final.json" \
  --out-full "$WORK/pins-full.final.json" --out-first-pair "$WORK/pins-first-pair.final.json" \
  > "$WORK/pin_build.final.json" 2> "$WORK/pin_build.final.err" )
[ -s "$WORK/pins-full.final.json" ] && [ -s "$WORK/pins-first-pair.final.json" ] || { echo STOP pins_missing; exit 2; }
sha256sum "$WORK/pins-full.final.json" "$WORK/pins-first-pair.final.json" > "$WORK/pins_final.sha256"
log "PIN_BUILD_OK"

log "VALIDATE_FINAL"
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$ROOT/src:$HARNESS/src:$ROOT/clientdeps:$PYDEPS" "$PY" -B - "$ROOT" "$WORK" <<'PYEOF' > "$WORK/validate_pins.final.json"
import hashlib, json, sys
from pathlib import Path
from r1.c3 import a4_pilot_batch as PB
root=Path(sys.argv[1]); work=Path(sys.argv[2])
roster=json.load(open(root/'roster.json'))
expected_limits={
 'pair_hours_first':221.19375,'pair_hours_retry':22.119375,
 'charged_runs_first':19740,'charged_runs_retry':1974,
 'manager_requests_first':78960,'manager_requests_retry':7896,
 'audit_fits':13160,'audit_cpu_hours':33.68,
 'manager_request_timeout_s':600.0,'max_attempts':2,
}
bounded=221.19375/987
out={}
for label,pin_name,expect_n,expect_fits in (('full','pins-full.final.json',987,13160),('first','pins-first-pair.final.json',3,40)):
    raw=(work/pin_name).read_bytes(); doc=json.loads(raw)
    PB.validate_pins(doc, roster=roster)
    sha=hashlib.sha256(raw).hexdigest()
    first_sha=hashlib.sha256((root/'roster.json').read_bytes()).hexdigest()
    lim=doc['limits']
    assert doc['bindings']['seed_registry']['sha256']==first_sha, 'seed_registry mismatch'
    assert doc['code_commit']=='18d745b3a59b97f127e8bbd3045a2fde255e9e91'
    assert len(doc['admissible_campaign_ids'])==expect_n, 'admissible count'
    assert len(doc['first_pair_campaign_ids'])==3
    assert doc['d3_templates']['L']['stage']=='a' and 'LADDER' in doc['d3_templates']['L']['arms']
    assert doc['durable_root']=='/var/tmp/pbc-20261218-59-a4c'
    assert doc['durable_copy_root']=='/work/dwong/pbc-20261218-59-a4c/campaign-copy'
    assert lim['audit_fits']==expect_fits, (label, lim)
    for k,v in expected_limits.items():
        if k=='audit_fits': continue
        assert lim[k]==v, (label,k,lim.get(k),v)
    assert lim['bounded_pair_hours_per_campaign']==bounded, (lim['bounded_pair_hours_per_campaign'], bounded)
    out[label]={'valid':True,'pins_sha256':sha,'admissible':len(doc['admissible_campaign_ids']),
                'first_pair':doc['first_pair_campaign_ids'],'limits':lim,
                'audit_fits':lim['audit_fits'],'code_commit':doc['code_commit'],
                'seed_registry_sha256':doc['bindings']['seed_registry']['sha256'],
                'bounded_pair_hours_per_campaign':lim['bounded_pair_hours_per_campaign'],
                'expected_bounded':bounded}
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "VALIDATE_FINAL_OK"

log "BATCH_DRY_RUN_FINAL"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONPATH="$ROOT/src:$HARNESS/src:$ROOT/clientdeps:$PYDEPS"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ROOT/roster.json" --pins "$WORK/pins-full.final.json" --dry-run > "$WORK/dryrun_full.json" 2> "$WORK/dryrun_full.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ROOT/roster.json" --pins "$WORK/pins-first-pair.final.json" --dry-run > "$WORK/dryrun_first.json" 2> "$WORK/dryrun_first.err"
"$PY" -B - "$ROOT" "$WORK" <<'PYEOF'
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
"$ROOT/a4_start_check.py" --root "$ROOT" --remaining-campaigns 987 --remaining-audit-fits 13160 --receipt "$WORK/startcheck_full_receipt.json" > "$WORK/startcheck_full.out" 2> "$WORK/startcheck_full.err"
"$ROOT/a4_start_check.py" --root "$ROOT" --remaining-campaigns 3 --remaining-audit-fits 40 --receipt "$WORK/startcheck_first_receipt.json" > "$WORK/startcheck_first.out" 2> "$WORK/startcheck_first.err"
"$PY" -B - "$ROOT" "$WORK" <<'PYEOF'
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
                'remaining_campaigns':r['remaining_campaigns'],'remaining_audit_fits':r['remaining_audit_fits']}
json.dump(out,open(work/'startcheck_summary.json','w'),indent=1,sort_keys=True)
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "START_CHECK_OK"

log "FINAL_STATE_CHECK"
( cd "$ROOT" && find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$WORK/root_entries_after.txt" )
( cd "$ROOT" && sha256sum a4_job.py a4_start_check.py launch_wrapper.py lease_runner.py roster.json observed.json x_model.json donor_counts_by_cell_and_fold.json folds.json clientdeps.sha256 scripts/*.sh scripts/*.py | sort -k2 > "$WORK/root_sha_after.txt" )
diff -u "$WORK/root_entries_before.txt" "$WORK/root_entries_after.txt"
diff -u "$WORK/root_sha_before.txt" "$WORK/root_sha_after.txt"
[ ! -e "$ROOT/pins-full.json" ] && [ ! -e "$ROOT/pins-first-pair.json" ] || { echo STOP pins_installed_illegally; exit 2; }
log "A_PINS_DRYRUN_DONE"
