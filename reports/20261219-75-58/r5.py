"""Reproduce the design-only profile from published artifacts. No host operations."""
import hashlib,json,subprocess
from pathlib import Path
assert __debug__
base="5b00a411ee55b1d0620c79328adf5fa98d5f0e57"
queue="1ed65850338458a81b7e5c7b3bddcee6a74cc228"
main="034b1556130db911437293a8224c0042faf62c81"
pins={}
def get(path,rev=base):
 data=subprocess.check_output(['git','show',rev+':'+path])
 pins[rev+':'+path]=hashlib.sha256(data).hexdigest()
 return data
def read(name):
 return json.loads(get('reports/20261219-'+name+'.json'))
def digest(s):return hashlib.sha256(s.encode()).hexdigest()
get('tasks/compute/20261219-75-h200-single-card-dual-service-test.md',queue)
get('reports/20261219-ada/TEARDOWN_DESIGN_RECORD.md',queue)
for name in ('ADA_CONTAINMENT_R1','ADA_EQUIVALENCE_R1','QUALIFICATION_PROTOCOL_R3'):
 get('reports/20261219-sci-packets/B4F_'+name+'_SCIENCE_RULING.md',queue)
for f in ['75-55-verification/build.sha256','75-55-verification/build51.sh','75-52.md','75-55.md','75-addendum-36-cost-qualification-plan.md','75-addendum-23-rehearsal/r4_job_files/replay75.py','4f-qualification-protocol-r3.md']:
 get('reports/20261219-'+f)
r=read('4f-stage-record-r8g')
binding=r['effective_binding']
for path,h in {**binding['code_files'],**binding['canonical_modules']}.items():
 assert hashlib.sha256(get(path,binding['active_commit'])).hexdigest()==h
assert hashlib.sha256(get('docs/r1/reports/b4f_20261219/PREDICTION_AND_ANALYSIS.md',main)).hexdigest()==r['prediction_sha256']
old=read('4f-qualification-protocol-r3')
model=read('75-addendum-51/comparison')
assert len(model['model_pins'])==14
ref=read('75-51-reference/reference')
fixture=read('75-addendum-23-rehearsal/r4_job_files/replay_fixture')
prices=read('75-53/prices')
assert len(ref['steps'])==len(fixture['steps'])==8
rows=[]
for x,y in zip(fixture['steps'],ref['steps']):
 row={k:x[k] for k in ['trial_id','seed','prompt_sha256','sidecar_state_sha256','sidecar_proposal_sha256']}
 assert all(y[k]==v for k,v in row.items())
 assert digest(x['prompt'])==row['prompt_sha256'] and digest(x['sidecar_state'])==row['sidecar_state_sha256']
 rows.append(row)
assert prices['counts']['parse']==prices['counts']['prompt_legal']==25
caps=[364]*3+[5367,120]+[6702]*4
assert caps==next(x for x in prices['options'] if x['pct']==25)['charges'][1:]
total=3024
ledger=[]
for job,w in zip(['greedy1','greedy2','sample','controller','rehearsal','digits_mlp__s6212','tabular_mlp__s6211','openml_climate__s6210','openml_credit_approval__s6214'],caps):
 total+=w
 ledger.append(dict(job=job,T=w-25,U_seconds=w-21,H_seconds=21,W=w,cumulative=total))
assert sum(caps[:4])==6459 and total==36411 and 36414-total==3
profile=dict(task='compute/20261219-75 addendum 57',revision=4,status='DESIGN HOLD',pins=pins,
 protocol_sha256=hashlib.sha256(Path(__file__).with_suffix('.md').read_bytes()).hexdigest(),
 code=binding['active_commit'],harness=binding['harness'],prediction=r['prediction_sha256'],
 inputs=rows,historical_counts=prices['counts'],refit_contracts=read('4f-extract-refit-pins')['locked_refits']['configs'],
 assets=model['model_pins'],reference_argv=model['argv_reference'],spent_seconds=3024,cap_seconds=36414,
 retry_seconds=0,A=4,D=1,L=[3,2,10,3],E=2,slowdown_max_ratio='1.25',serial_seconds=ledger,
 inherited={k:old['rules'][k] for k in ('Fixed engineering fixtures','Frozen timing and size','CPU accounting')})
from decimal import Decimal as D
here=Path(__file__).parent
q5='4fffd71a4be957950e29d50f3e281694bbd0422c'
c5='6796686a75fa9151f308f00c6ce84762b50acfc4'
stem='20261219-4f-qualification-protocol-r4'
for ext in ['md','py','json']:
 name=stem+'.'+ext
 raw=get('reports/'+name,c5)
 assert raw==(here/name).read_bytes()
 if ext=='json':
  assert hashlib.sha256(raw).hexdigest()=='b67d99fd4130bacac71654daac8c1d66bdf8c3c7e348078cc88238196279b1b5'
  assert json.loads(raw)['serial_seconds']==ledger
get('tasks/compute/20261219-75-h200-single-card-dual-service-test.md',q5)
get('reports/20261219-sci-packets/B4F_QUALIFICATION_PROTOCOL_R4_SCIENCE_RULING.md',q5)
for f in ['4f-stage-record-r8e.json','4f-stage-record-r8f.json','75-53.md','75-53/price.py','4f-remaining-allowances.json','75-addendum-36-cost-qualification-plan.json']:
 get('reports/20261219-'+f,c5)
annex={}
for key,h in list(pins.items()):
 rev,path=key.split(':',1)
 if path.startswith(('reports/','docs/','tasks/')):
  raw=get(path,rev)
  assert hashlib.sha256(raw).hexdigest()==h
  data=raw.decode()
  if path.startswith('tasks/'):
   if rev!=q5: continue
   data='## Addendum 57'+data.split('## Addendum 57',1)[1].split('## Addendum 59')[0]
  annex[path]=data
assert all(x['W']==x['T']+25<=6702 and x['W']==x['U_seconds']+x['H_seconds'] for x in ledger)
wall=4*D('1260.951519')+2*D('112.392880')+D('17.787096')+D('43.357235')
assert wall==D('5329.736167') and wall*D('1.003')>5342
profile.update(task='compute/20261219-75 addenda 58–59',revision=5,annex=annex,
 generator_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
 ordinal=5,pool=False,controller_margin_seconds=str(5342-wall),
 cpu_seal=dict(ordered_rows=fixture['steps'],historical=ref,greedy_seeds=[x['seed'] for x in rows],
 sampled_modes=['isolated','co_ab','co_ba'],pair_seed=rows[0]['seed']+1000003,
 missing=['independent rendering and IDs','independent K/P matched refits and decisions']))
print(json.dumps(profile,indent=2,sort_keys=True,ensure_ascii=False))
