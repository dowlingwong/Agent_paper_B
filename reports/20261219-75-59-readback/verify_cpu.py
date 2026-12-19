"""Offline r5 fixture check. No learned K/P inputs or forecasts."""
import hashlib,json,math,statistics,sys
from pathlib import Path
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
raw=Path(sys.argv[1]).read_bytes()
assert sha(raw)=='ced8fe3bac65e9df410d8425ffc450064368ae2fa27e9e39c5e01fd46a1283e6'
profile=json.loads(raw)
seal=profile['cpu_seal']
hist=seal['historical']
ref=Path(sys.argv[2]).read_bytes()
assert sha(ref)==hist['receipt_sha256']
old=json.loads(ref)
rows=seal['ordered_rows']
assert len(rows)==len(hist['steps'])==len(profile['inputs'])==8
decisions={'L':[],'X':[]}
normal=statistics.NormalDist()
counts=[]
for i,row in enumerate(rows):
 seed=int(sha(f"{row['instance_seed']}:{row['trial_step']}".encode())[:8],16)
 assert seed==seal['greedy_seeds'][i]==row['seed']
 for key in ('prompt','sidecar_proposal','sidecar_state'):
  assert sha(row[key].encode())==row[key+'_sha256']
 for k,v in profile['inputs'][i].items():assert row[k]==v==hist['steps'][i][k]
 counts.append(hist['steps'][i]['usage']['prompt_tokens'])
 sig=row['sigma_node']
 delta=row['delta_hat']
 p=row['a1_vector']
 centers=(-4,-2.5,-1.5,-.75,-.325,0,.325,.75,1.5,2.5,4)
 assert len(p)==12 and min(p)>=0 and sig>0
 def avg(power):
  return math.fsum(w*x**power for w,x in zip(p[1:],centers))/math.fsum(p[1:])
 m=avg(1)
 v=max(.15**2,avg(2)-m*m)
 t=-m/v
 z=(m-t)/math.sqrt(1+v)
 execute=(1-p[0])*(m*normal.cdf(z)+v*normal.pdf(z)/math.sqrt(1+v))>=.1
 for arm,run,keep in [('L',True,delta>row['ladder_eta']),('X',execute,execute and delta/sig>t)]:
  decisions[arm].append(['skip' if not run else 'keep' if keep else 'discard',run,keep])
assert set(old['replay_ledgers'])==set(seal['sampled_modes'])
for mode,orders in old['replay_ledgers'].items():
 assert sorted(orders)==['KPLX','XLPK']
 for arms in orders.values():
  for k,v in decisions.items():assert v==arms[k]['decisions']
assert seal['pair_seed']==rows[0]['seed']+1000003
assert len(old['http_exchanges'])==50
for req in old['requests']:
 if req['mode']=='isolated_sidecar':continue
 group=req.get('responses_proposer',req.get('responses'))
 assert [x['prompt_tokens'] for x in group]==counts
assert old['concurrent_pair']['proposer']['prompt_tokens']==counts[0]
out=dict(profile_sha256=sha(raw),historical_sha256=sha(ref),historical_lengths=counts,decisions=decisions,
 greedy_starts=2,greedy_temperature=0,sampled_temperature=.2,max_tokens=4096,cache_prompt=False,
 ordered_seeds=seal['greedy_seeds'],concurrent_ab_extra_row=0,concurrent_ab_extra_seed=seal['pair_seed'],
 sampled_order=seal['sampled_modes'],historical_counts=profile['historical_counts'])
print(json.dumps(out,sort_keys=True,indent=2))
