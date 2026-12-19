import json, hashlib, math
from pathlib import Path
assert __debug__
def sha(b): return hashlib.sha256(b).hexdigest()
def load(p): return json.loads(p.read_bytes())
root=Path('../20261219-76-d3c-stage-record')
dep=root/'deployment_bindings'
roster=root/'roster.json'
pins=dep/'proposer_pins.json'
assert sha(roster.read_bytes())=='a0a1b50a19a662b616aa74863f79dccadb8f462e3000f56d119a2c63b4f67fda'
assert sha(pins.read_bytes())=='4a558b7bf7d7c1cc44da77b91f8af00f2bee1b7e951929df3212a917d91b3b90'
ids=load(roster)['campaign_ids']
arms=['A0','A2','A3','A5']
rows=[]
for i in range(36):
 s=71001+i
 task=['mlab_cifar10','mlgym_fmnist','mlgym_breakout_minatar'][i//12]
 assert ids[i*4:i*4+4]==[f'd3c:{a}:{task}__s{s}' for a in arms]
 rows.append(dict(start=s,task=task,audit=list(range(72001+10*i,72011+10*i)),
   verify=[[73001+160*i+2*j+p for p in range(2)] for j in range(80)],
   proposer=[int(sha(f'{s}:{j}'.encode())[:8],16) for j in range(1,81)]))
assert len(ids)==144
def digest(x):return sha(json.dumps(x,sort_keys=True,separators=(',',':')).encode())
requests=[dict(model='gemma4_31b',messages=[dict(role='user',content='Synthetic '+row['task']+' fixture. Return an empty edit.')],temperature=0.2,seed=row['proposer'][0],max_tokens=4096,response_format=load(pins)['schema']['response_format'],cache_prompt=False) for row in rows[::12]]
assert all(set(r)==set(load(pins)['decoding']['request_payload_fields']) for r in requests)
paths=[roster,pins,root/'pins.json',dep/'DEPLOYMENT_PINS.json',dep/'trackp_ada_v1.json',dep/'D3C_PREDECLARATION_DRAFT_20261215_R8.md',root/'D3C_STAGE_RECORD_20261219.md']
paths += [Path('../20261219-'+f) for f in ['d3c-inherited-terms-extract-r8.json','76-d3c-stage-record-r8.json','76-ada22/raw.log','76-ada21/changed21.sha256','75-55-verification/build.sha256','75-55-verification/build51.sh','75-addendum-51/comparison.json','75-59-readback/SHA256SUMS']]
q=math.ceil(8440.21)
def up(n):return (n*10**6+3599)//3600
price={k:up(n) for k,n in dict(qualification=q,production_unit=q,production_36=q*36,contingency=q,all_38=38*q).items()}
assert sum([price['production_unit']]*38)<128000000
print(json.dumps(dict(inputs={str(p):sha(p.read_bytes()) for p in paths},micro_gpu_hours=price,
 requests=requests,requests_sha256=digest(requests),decoding=load(pins)['decoding'],seed_table_sha256=digest(rows),first_calls=[{k:v[:1] if isinstance(v,list) else v for k,v in row.items()} for row in rows[::12]]),indent=2))
