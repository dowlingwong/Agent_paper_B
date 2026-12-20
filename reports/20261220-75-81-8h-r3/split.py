"""Reproduce the prospective union split from cleared L1 root metadata only."""
import hashlib
import json
import subprocess
from pathlib import Path

assert __debug__
source = Path('reports/20261219-75-63')
arms = json.loads((source/'contracts.json').read_bytes())['item2_refit']['inputs_binding']['arms']
assert arms['K']['inputs'] == arms['P']['inputs']
assert arms['K']['excluded_groups'] == arms['P']['excluded_groups']
def load(row):
    raw = subprocess.check_output(['git', 'show', row['commit']+':'+row['path']])
    assert hashlib.sha256(raw).hexdigest() == row['sha256']
    return json.loads(raw)

grid, folds = map(load, arms['K']['inputs'][:2])
assert grid == json.loads((source/'grid.json').read_bytes())
assert grid['folds_sha256'] == arms['K']['inputs'][1]['sha256']
def key(root):
    return hashlib.sha256(('paperb_kev_fold_inner/v1:'+root).encode()).hexdigest()

roots = [r for f in folds['folds'] for r in f['roots']]
assert len(roots) == len(set(roots)) == 72
tasks = sorted({r.split('__s')[0] for r in roots})
assert len(tasks) == 8
out = {}
for task in tasks:
    rr = sorted((r for r in roots if r.startswith(task+'__s')),key=key)
    assert len(rr) == 9
    for fold in folds['folds']:
        plan = grid['fold_plans'][str(fold['fold'])]
        assert set(plan['heldout_roots']) == set(fold['roots'])
        train = [r for r in rr if r not in fold['roots']]
        assert len(train) == 6 and set(train[:4]) <= set(plan['sft_roots'])
        assert train[4] in plan['early_stop_roots'] and train[5] in plan['calibration_roots']
    out[task] = dict(calibration=rr[:1],early_stop=rr[1:2],sft=rr[2:])
print(json.dumps(dict(status='prospective root partition only',roles=out,
                      sources=arms['K']['inputs'][:2], exclusions_required=arms['K']['excluded_groups']),
                 sort_keys=True, indent=2))
