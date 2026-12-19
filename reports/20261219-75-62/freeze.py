import json, hashlib, math
from pathlib import Path
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
root=Path('..')
files=['4f-stage-record-r8g.json','75-61/r6.json','75-58/r5.json','75-addendum-23-rehearsal/r4_job_files/replay_fixture.json','75-addendum-23-rehearsal/r4_job_files/replay75.py','75-59-readback/SHA256SUMS']
raw=[(root/('20261219-'+f)).read_bytes() for f in files]
g,r,parent,fixture=map(json.loads,raw[:4])
assert sha(raw[1])=='89dc497d293b7d0adc7cd207617955f74cfaba95438145942a455d026521a47b'
assert parent==r['parent'] and g['effective_binding']['active_commit']==parent['code']
seal=parent['cpu_seal']
calls=[]
for mode in ['greedy1','greedy2','isolated','co_ab','concurrent','co_ba']:
 for i,row in enumerate(fixture['steps'][:1 if mode=='concurrent' else 8]):
  assert row['seed']==seal['greedy_seeds'][i] and row['prompt_sha256']==parent['inputs'][i]['prompt_sha256']
  body=dict(model='gemma4_31b',messages=[dict(role='user',content=row['prompt'])],max_tokens=4096,temperature=0 if mode.startswith('greedy') else 0.2,seed=seal['pair_seed'] if mode=='concurrent' else row['seed'],cache_prompt=False)
  old=json.dumps(body).encode()
  body['max_tokens']=128
  new=json.dumps(body).encode()
  assert old.replace(b'"max_tokens": 4096',b'"max_tokens": 128',1)==new
  calls.append([mode,i,sha(old),sha(new)])
assert len(calls)==41
prices={}
for rate in ['1','1.25']:
 rows=r['pricing']['128_'+rate+'_historic']['rows']
 costs=[max(t,x[2])+25 for t,x in zip([339]*3+[5342,95]+[6677]*4,rows)]
 assert costs==[x[4] for x in rows] and costs[4]==120
 prices[rate]=dict(rows=dict(zip([x[0] for x in rows],costs)),phase1=sum(costs[:4]),total=3024+sum(costs))
assert [x['total'] for x in prices.values()]==[36473,37894]
print(json.dumps(dict(version='8h',status='HOLD',option='A',inputs=dict(zip(files,map(sha,raw))),active=g['effective_binding']['active_commit'],prediction=g['prediction_sha256'],calls=calls,prices=prices,refits=parent['refit_contracts'],gpu=5,other_max_tokens=4096,refit_cap_s=7200,job_cap_s=6702),indent=2))
