#!/bin/bash
set -euo pipefail
HOST="deepthought2"
ROOT="/var/tmp/pbc-20261218-59-a4c"
WORK="/var/tmp/pbc-20261218-61-add4b-work-a"
OLDWORK="/var/tmp/pbc-20261218-61-add3-work-a2"
PY="/home/dwong/anaconda3/bin/python3"
HARNESS="/ceph/dwong/pbc-20261216-16-a4/harness"
PYDEPS="/ceph/dwong/pbc-20261216-16-a4/pydeps"
BASE="ef936d76b7be9adf4d9d3a13a8506172dee6be8f"
NEW="e968cc0e555d6523a2ddc6740758e28b41d6cbe7"
export PYTHONDONTWRITEBYTECODE=1
log(){ echo "=== $(date -u +%FT%TZ) $*"; }
cd "$WORK"
log "START host=$(hostname -s)"
[ "$(hostname -s)" = "$HOST" ] || { echo STOP wrong_host; exit 2; }
[ -d "$ROOT/src" ] || { echo STOP root_missing; exit 2; }
[ "$(git -C "$ROOT/src" rev-parse HEAD)" = "$BASE" ] || { echo STOP src_head_pre; exit 2; }
[ -z "$(git -C "$ROOT/src" status --porcelain --untracked-files=all)" ] || { echo STOP src_dirty_pre; exit 2; }
[ "$(sha256sum "$ROOT/roster.json" | cut -d' ' -f1)" = "eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49" ] || { echo STOP roster_sha; exit 2; }
[ "$(sha256sum "$WORK/limits.final.json" | cut -d' ' -f1)" = "846c6cc5d2f6a8ef321339ca7a828cebc05ee498640a59bbb12a7b4714ee2f62" ] || { echo STOP limits_sha; exit 2; }
[ "$(sha256sum "$WORK/environment.add4b.json" | cut -d' ' -f1)" = "c871059331947e65ffc564947d8bb1e14f0a0c07f00394de152565f199aff484" ] || { echo STOP env_sha; exit 2; }
[ -f "$WORK/roots.a.final.json" ] || { echo STOP roots_missing; exit 2; }
[ ! -e "$WORK/pins-full.add4b.json" ] && [ ! -e "$WORK/pins-first-pair.add4b.json" ] || { echo STOP output_exists; exit 2; }
[ ! -e "$ROOT/pins-full.json" ] && [ ! -e "$ROOT/pins-first-pair.json" ] || { echo STOP root_already_has_pins; exit 2; }

( cd "$ROOT" && find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$WORK/root_entries_before.txt" )
( cd "$ROOT" && sha256sum a4_job.py a4_start_check.py launch_wrapper.py lease_runner.py roster.json observed.json x_model.json donor_counts_by_cell_and_fold.json folds.json clientdeps.sha256 scripts/*.sh scripts/*.py | sort -k2 > "$WORK/root_sha_before.txt" )
git -C "$ROOT/src" rev-parse HEAD > "$WORK/src_head_before.txt"

log "FETCH_ORIGIN"
git -C "$ROOT/src" fetch origin main > "$WORK/fetch.out" 2> "$WORK/fetch.err"
git -C "$ROOT/src" cat-file -e "$NEW^{commit}"
git -C "$ROOT/src" diff --name-only "$BASE" "$NEW" > "$WORK/diff_names_ef936d76b_e968cc0e5.txt"
"$PY" -B - "$WORK" <<'PYEOF'
import sys
from pathlib import Path
got=(Path(sys.argv[1])/"diff_names_ef936d76b_e968cc0e5.txt").read_text().splitlines()
expected=["r1/c3/a4_confirmation_release.py","r1/tests/test_a4_confirmation_release.py"]
assert got==expected, (got, expected)
PYEOF
log "DIFF_NAMES_OK"

log "MOVE_SRC"
git -C "$ROOT/src" checkout --detach "$NEW" > "$WORK/checkout.out" 2> "$WORK/checkout.err"
[ "$(git -C "$ROOT/src" rev-parse HEAD)" = "$NEW" ] || { echo STOP src_head_post; exit 2; }
[ -z "$(git -C "$ROOT/src" status --porcelain --untracked-files=all)" ] || { echo STOP src_dirty_post; exit 2; }
git -C "$ROOT/src" rev-parse HEAD > "$WORK/src_head_after.txt"
log "SRC_AT_E968CC0E5_CLEAN"

log "ENV_DELTA_CHECK"
"$PY" -B - <<'PYEOF' > "$WORK/env_delta_check.json"
import hashlib, json
from pathlib import Path
work=Path("/var/tmp/pbc-20261218-61-add4b-work-a")
old=Path("/var/tmp/pbc-20261218-61-add3-work-a2/environment.add3.json").read_bytes()
new=(work/"environment.add4b.json").read_bytes()
old_doc=json.loads(old); new_doc=json.loads(new)
assert old.count(b"ef936d76b7be9adf4d9d3a13a8506172dee6be8f")==1
assert new==old.replace(b"ef936d76b7be9adf4d9d3a13a8506172dee6be8f", b"e968cc0e555d6523a2ddc6740758e28b41d6cbe7")
old_doc["code_commit"]="e968cc0e555d6523a2ddc6740758e28b41d6cbe7"
assert old_doc==new_doc
print(json.dumps({"old_sha256":hashlib.sha256(old).hexdigest(),"new_sha256":hashlib.sha256(new).hexdigest(),"only_code_commit_changed":True,"old_code_commit":json.loads(old)["code_commit"],"new_code_commit":new_doc["code_commit"]},indent=1,sort_keys=True))
PYEOF
log "ENV_DELTA_OK"

log "PIN_BUILD_ADD4B"
( cd "$ROOT/src" && PYTHONPATH="$ROOT/src" "$PY" -B -m r1.c3.a4_pin_builder \
  --roster "$ROOT/roster.json" --environment "$WORK/environment.add4b.json" \
  --limits "$WORK/limits.final.json" --roots "$WORK/roots.a.final.json" \
  --out-full "$WORK/pins-full.add4b.json" --out-first-pair "$WORK/pins-first-pair.add4b.json" \
  > "$WORK/pin_build.add4b.json" 2> "$WORK/pin_build.add4b.err" )
[ -s "$WORK/pins-full.add4b.json" ] && [ -s "$WORK/pins-first-pair.add4b.json" ] || { echo STOP pins_missing; exit 2; }
sha256sum "$WORK/pins-full.add4b.json" "$WORK/pins-first-pair.add4b.json" > "$WORK/pins.add4b.sha256"
log "PIN_BUILD_OK"

log "VALIDATE_AND_DIFF"
AR_HARNESS_ROOT="$HARNESS" PYTHONPATH="$ROOT/src:$HARNESS/src:$ROOT/clientdeps:$PYDEPS" "$PY" -B - <<'PYEOF' > "$WORK/validate_pins.add4b.json"
import hashlib, json
from pathlib import Path
from r1.c3 import a4_pilot_batch as PB
root=Path("/var/tmp/pbc-20261218-59-a4c")
work=Path("/var/tmp/pbc-20261218-61-add4b-work-a")
oldwork=Path("/var/tmp/pbc-20261218-61-add3-work-a2")
NEW="e968cc0e555d6523a2ddc6740758e28b41d6cbe7"
roster=json.load(open(root/'roster.json'))
expected_limits={
 'pair_hours_first':221.19375,'pair_hours_retry':22.119375,
 'charged_runs_first':19740,'charged_runs_retry':1974,
 'manager_requests_first':78960,'manager_requests_retry':7896,
 'audit_fits':13160,'audit_cpu_hours':33.68,
 'manager_request_timeout_s':600.0,'max_attempts':2,
}
bounded=221.19375/987

def diff(a,b,path=""):
    if type(a) is not type(b):
        return [{"path":path,"old":a,"new":b}]
    if isinstance(a,dict):
        out=[]
        for k in sorted(set(a)|set(b)):
            p=(path+"."+k).lstrip(".")
            if k not in a: out.append({"path":p,"old":None,"new":b[k],"old_missing":True})
            elif k not in b: out.append({"path":p,"old":a[k],"new":None,"new_missing":True})
            else: out+=diff(a[k],b[k],p)
        return out
    if isinstance(a,list):
        return [] if a==b else [{"path":path,"old":a,"new":b}]
    return [] if a==b else [{"path":path,"old":a,"new":b}]

out={}
for label,pin_name,old_name,expect_n,expect_fits in (
    ('full','pins-full.add4b.json','pins-full.add3.json',987,13160),
    ('first','pins-first-pair.add4b.json','pins-first-pair.add3.json',3,40)):
    raw=(work/pin_name).read_bytes(); doc=json.loads(raw)
    PB.validate_pins(doc, roster=roster)
    sha=hashlib.sha256(raw).hexdigest()
    old_raw=(oldwork/old_name).read_bytes(); old=json.loads(old_raw)
    lim=doc['limits']
    assert doc['bindings']['seed_registry']['sha256']=="eefe6f51a33da35db2569b8f354c5c4f5008c6b0046670aa534d052c078a6c49"
    assert doc['code_commit']==NEW, doc['code_commit']
    assert len(doc['admissible_campaign_ids'])==expect_n
    assert len(doc['first_pair_campaign_ids'])==3
    assert doc['d3_templates']['L']['stage']=='a' and 'LADDER' in doc['d3_templates']['L']['arms']
    assert doc['durable_root']=='/var/tmp/pbc-20261218-59-a4c'
    assert doc['durable_copy_root']=='/work/dwong/pbc-20261218-59-a4c/campaign-copy'
    assert lim['audit_fits']==expect_fits
    for k,v in expected_limits.items():
        if k=='audit_fits': continue
        assert lim[k]==v, (label,k,lim.get(k),v)
    assert lim['bounded_pair_hours_per_campaign']==bounded
    changes=diff(old,doc)
    out[label]={'valid':True,'pins_sha256':sha,'old_pins_sha256':hashlib.sha256(old_raw).hexdigest(),
                'admissible':len(doc['admissible_campaign_ids']),
                'first_pair':doc['first_pair_campaign_ids'],'limits':lim,
                'audit_fits':lim['audit_fits'],'code_commit':doc['code_commit'],
                'old_code_commit':old['code_commit'],
                'seed_registry_sha256':doc['bindings']['seed_registry']['sha256'],
                'bounded_pair_hours_per_campaign':lim['bounded_pair_hours_per_campaign'],
                'diff_fields':changes,
                'diff_field_paths':[c['path'] for c in changes]}
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "VALIDATE_AND_DIFF_OK"

log "BATCH_DRY_RUN_ADD4B"
export AR_HARNESS_ROOT="$HARNESS"
export PYTHONPATH="$ROOT/src:$HARNESS/src:$ROOT/clientdeps:$PYDEPS"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ROOT/roster.json" --pins "$WORK/pins-full.add4b.json" --dry-run > "$WORK/dryrun_full.add4b.json" 2> "$WORK/dryrun_full.add4b.err"
"$PY" -B -m r1.c3.a4_pilot_batch --roster "$ROOT/roster.json" --pins "$WORK/pins-first-pair.add4b.json" --dry-run > "$WORK/dryrun_first.add4b.json" 2> "$WORK/dryrun_first.add4b.err"
"$PY" -B - "$ROOT" "$WORK" <<'PYEOF'
import hashlib, json, sys
from collections import Counter
from pathlib import Path
root=Path(sys.argv[1]); work=Path(sys.argv[2])
roster=json.load(open(root/'roster.json'))
out={}
for label,fn,expect_n,expect_pins in (('full','dryrun_full.add4b.json',987,'pins-full.add4b.json'),('first','dryrun_first.add4b.json',3,'pins-first-pair.add4b.json')):
    d=json.load(open(work/fn))
    assert d.get('dry_run') is True
    assert d['campaigns']==expect_n==len(d['manifests'])
    assert d['roster_sha256']==roster['roster_sha256']
    pins_sha=hashlib.sha256((work/expect_pins).read_bytes()).hexdigest()
    assert d['pins_sha256']==pins_sha
    arms=Counter(m['arm'] for m in d['manifests'])
    assert set(arms)=={'F','X','L'}
    rows=[{'order':m['order'],'campaign_id':m['campaign_id'],'arm':m['arm'],'manifest_sha256':m['manifest_sha256']} for m in d['manifests']]
    (work/f'manifest_digests_{label}.add4b.json').write_text(json.dumps(rows,indent=1,sort_keys=True)+'\n')
    (work/f'manifest_digests_{label}.add4b.txt').write_text(''.join(f"{r['order']:03d}\t{r['campaign_id']}:{r['arm']}\t{r['manifest_sha256']}\n" for r in rows))
    out[label]={'campaigns':d['campaigns'],'manifests':len(d['manifests']),
                'arms':dict(sorted(arms.items())),'pins_sha256':pins_sha,
                'roster_sha256':d['roster_sha256'],
                'first_three':rows[:3],
                'manifest_digests_sha256':hashlib.sha256((work/f'manifest_digests_{label}.add4b.txt').read_bytes()).hexdigest()}
    if label=='first':
        pins=json.loads((work/expect_pins).read_text())
        got=[f"{r['campaign_id']}:{r['arm']}" for r in rows]
        assert got==pins['first_pair_campaign_ids'], (got,pins['first_pair_campaign_ids'])
json.dump(out,open(work/'dryrun_summary.add4b.json','w'),indent=1,sort_keys=True)
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "DRYRUN_OK"

log "START_CHECK_ADD4B"
"$ROOT/a4_start_check.py" --root "$ROOT" --remaining-campaigns 987 --remaining-audit-fits 13160 --receipt "$WORK/startcheck_full_receipt.add4b.json" > "$WORK/startcheck_full.add4b.out" 2> "$WORK/startcheck_full.add4b.err"
"$ROOT/a4_start_check.py" --root "$ROOT" --remaining-campaigns 3 --remaining-audit-fits 40 --receipt "$WORK/startcheck_first_receipt.add4b.json" > "$WORK/startcheck_first.add4b.out" 2> "$WORK/startcheck_first.add4b.err"
"$PY" -B - "$ROOT" "$WORK" <<'PYEOF'
import json, sys
from pathlib import Path
work=Path(sys.argv[2])
pins=json.load(open(work/'pins-full.add4b.json'))
first=json.load(open(work/'pins-first-pair.add4b.json'))
out={}
for label,receipt,doc in (('full','startcheck_full_receipt.add4b.json',pins),('first','startcheck_first_receipt.add4b.json',first)):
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
json.dump(out,open(work/'startcheck_summary.add4b.json','w'),indent=1,sort_keys=True)
print(json.dumps(out,indent=1,sort_keys=True))
PYEOF
log "START_CHECK_OK"

log "FINAL_STATE_CHECK"
( cd "$ROOT" && find . -maxdepth 1 -mindepth 1 -printf '%f %y\n' | sort > "$WORK/root_entries_after.txt" )
( cd "$ROOT" && sha256sum a4_job.py a4_start_check.py launch_wrapper.py lease_runner.py roster.json observed.json x_model.json donor_counts_by_cell_and_fold.json folds.json clientdeps.sha256 scripts/*.sh scripts/*.py | sort -k2 > "$WORK/root_sha_after.txt" )
diff -u "$WORK/root_entries_before.txt" "$WORK/root_entries_after.txt"
diff -u "$WORK/root_sha_before.txt" "$WORK/root_sha_after.txt"
[ "$(git -C "$ROOT/src" rev-parse HEAD)" = "$NEW" ] || { echo STOP src_head_final; exit 2; }
[ -z "$(git -C "$ROOT/src" status --porcelain --untracked-files=all)" ] || { echo STOP src_dirty_final; exit 2; }
[ ! -e "$ROOT/pins-full.json" ] && [ ! -e "$ROOT/pins-first-pair.json" ] || { echo STOP pins_installed_illegally; exit 2; }
log "A_ADD4B_DONE"
