import hashlib,json,subprocess,math
from pathlib import Path
C='845d5e722a5059a83d79a0ec6e1a9758ccaa0c3f'
B='4d9d452566652d5abdb9d64a531b27509cd55f03'
M='034b1556130db911437293a8224c0042faf62c81'
def git(*a):return subprocess.check_output(['git',*a])
def sha(b):return hashlib.sha256(b).hexdigest()
index={}
def get(c,p,out=None,h=None):
    c=git('rev-parse',c).decode().strip()
    b=git('show',c+':'+p)
    assert h is None or h==sha(b),p
    index[p]=[c,sha(b),len(b),out]
    if out:
        assert len(b)<=60000
        Path(out).write_bytes(b)
    return json.loads(b) if p.endswith('.json') else b
def report(p,*args):return get(C,'reports/20261219-'+p,*args)
profile=report('75-62/profile.json','profile.json')
for k,h in profile['inputs'].items():report(k,'8g.json' if 'r8g' in k else None,h)
e=report('75-61/r6-extract.json','r6-extract.json')
assert e['r6_sha256']==profile['inputs']['75-61/r6.json']
assert e['parent_extract']['r5_json_sha256']==profile['inputs']['75-58/r5.json']
for p in ['75-58/r5.md','75-61/r6.md','75-59-readback/README.md','75-62/8h.md']:
    report(p,'render.md' if '59-' in p else p.split('/')[-1])
get(M,'docs/r1/reports/b4f_20261219/PREDICTION_AND_ANALYSIS.md','prediction.md',json.load(open('8g.json'))['prediction_sha256'])
q=report('75-addendum-42/qualification_seed_check.json','exposure.json')
from collections import Counter
hits=q['published_registry_collisions']
assert q['full_collision_check']=='FAIL' and len(hits)==88
assert set(Counter(i['seed'] for i in hits).values())=={2}
assert len({(i['seed'],i['registry']) for i in hits})==88
pins=report('4f-extract-refit-pins.json','pins.json')
def load(r,out=None):return get(r['commit'],r['path'],out,r['sha256'])
load(pins['active_binding']['stage_inputs'],'inputs.json')
j=load(pins['locked_refits']['actual_contract_results'],'contracts.json')['item2_refit']
load(j['selection_result'])
arms=j['inputs_binding']['arms']
assert arms['K']['inputs']==arms['P']['inputs']
f,folds,reading=[load(r,out) for r,out in zip(arms['K']['inputs'],['grid.json',None,None])]
assert f['kev_recipe']==j['recipe'] and len(f['fit_configurations'])==27
for p in ['b4f_contracts','kev_fold_inputs','kev_fold_materialize','kev_fold_selector','train/model','train/trainer','train/sft','train/sft_data','train/losses','train/metrics','train/serialize_t1']:
    get(B,'r1/c3/'+p+'.py')
Path('sources.json').write_text(json.dumps(index,indent=2)+'\n')
# Three modes, serial manager grid once, paired grid once. Charge every pair separately.
X=[256,512,1024,2048,4096,8192,16384,32768]
Y=[256,512,1024,2048,4096]
def call(x,y):return .301912+.001358400*x+.028934645*y
grid=sum(call(min(x,32768-y),y) for x in X for y in Y)
cold=17.787096+43.357235+14.671+11.086519+44.174
side=68.218880/80
# AB, BA each with a sidecar, isolated serial controls
raw=[cold+grid+40*side]*3+[cold+174.370+80*side+sum(call(x,128) for x in e['counts'])]
rows=[math.ceil(1.25*r)+25 for r in raw]
assert max(rows)<=6702
print(raw,rows,sum(rows),sum(rows)+37894,(sum(rows)+37894)/3600)
