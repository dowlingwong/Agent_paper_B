"""Generate CPU-only non-study shapes. Never invokes a model or opens a dataset."""
import hashlib, json, subprocess, re
from pathlib import Path
C='a95e51e767ec094b80f8ff4fd41f388b048b9a2d'
P='8db7b3b1d4262cf80a74fb2c996f6945036f7b19'
pins={}
def get(c,p):
    data=subprocess.check_output(['git','show',c+':'+p])
    pins[c+':'+p]=hashlib.sha256(data).hexdigest()
    return data
seal=json.loads(get(C,'reports/20261219-76-ada24/seal.json'))
rates=[]
for mode in ('iso','ab','ba'):
    log=get(C,'reports/20261219-75-addendum-23-r4-pass/receipt/proposer_'+mode+'.log')
    rates.extend(map(float,re.findall(rb'\| +eval time = .*?, +([0-9.]+) tokens per second',log)))
assert len(rates)==25 and min(rates)==34.24 and max(rates)==35.18
nodes=['mlab_cifar10','mlgym_fmnist','mlgym_breakout_minatar']
raw=get(P,'docs/r1/reports/g5_rel_t1_g1b_20261126/seven/runs.jsonl')
assert hashlib.sha256(raw).hexdigest()=='1f56c0681d3a6cbd8005b3ee45da4ef2680d9354c869a0d16433b72afc971385'
records=list(map(json.loads,raw.splitlines()))
prefix='synthetic/d3c/ada26/calibration/v1/'
def seed(name):
    return int(hashlib.sha256((prefix+name).encode()).hexdigest()[:8],16)
calls=[]
for x in [256,512,1024,2048,4096,8192,16384,32768]:
    for y in [256,512,1024,2048,4096]:
        name=f'prefill-{x}-decode-{y}'
        calls.append(dict(id=prefix+name,seed=seed(name),input_including_template=min(x,32768-y),
                          max_tokens=y,cache_prompt=False,padding_cycle=' synthetic'))
shapes=[]
for n in nodes:
    t=max(r['wall_seconds'] for r in records if r['node']==n)
    for role in ['baseline','proposal','candidate1','incumbent1','candidate2','incumbent2',
                 'audit_start','audit_final','A5']:
        name=n+'/'+role
        shapes.append(dict(id=prefix+name,seed=seed(name),node=n,role=role,
                           slowest_seconds=t,feature_tokens=1024 if role=='A5' else None))
seeds={i['seed'] for i in calls+shapes}
assert len(seeds)==67 and not seeds.intersection(i['seed'] for i in seal['requests'])
plan=dict(status='STOP before rendering or acquisition',pins=pins,reference_tps=rates,
          requests=calls,shapes=shapes,decoder=seal['decoding'],template=seal['requests'][0]['response_format'])
Path('cpu-plan.json').write_text(json.dumps(plan,indent=2,sort_keys=True)+'\n')
for rate in (34.24,35.18,59.45):
    print(rate,320*4096/rate,36*320*4096/rate/3600,320*512/rate)
print('optimistic seconds per row',int((128-2.344723)*3600/38))
