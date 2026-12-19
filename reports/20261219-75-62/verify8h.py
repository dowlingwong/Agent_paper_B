"""Run from report directory with candidate root on PYTHONPATH."""
import hashlib, json
from decimal import Decimal
from pathlib import Path
from r1.c3 import b4f_ada8h as g
assert __debug__
raw=Path('profile.json').read_bytes()
p=g.profile(raw)
fixture=Path('replay_fixture.json')
if not fixture.exists():
    fixture=Path('../20261219-75-addendum-23-rehearsal/r4_job_files/replay_fixture.json')
assert g.digest(fixture.read_bytes())==p['inputs']['75-addendum-23-rehearsal/r4_job_files/replay_fixture.json']
steps=json.loads(fixture.read_bytes())['steps']
originals=[]
def reject(f,*args):
    try:f(*args)
    except ValueError:return
    raise AssertionError('unsafe acceptance')
for pos,(mode,i,old,new) in enumerate(p['calls']):
    s=steps[i]
    body={'model':'gemma4_31b','messages':[{'role':'user','content':s['prompt']}],
          'max_tokens':4096,'temperature':0 if pos<16 else .2,'seed':s['seed']+(1000003 if pos==32 else 0),'cache_prompt':False}
    b=json.dumps(body).encode()
    originals.append(b)
    sent=g.serialize(raw,pos,mode,i,b)
    assert json.loads(sent)==body|{'max_tokens':128}
    reject(g.admit,raw,pos,mode,i,b)
    reject(g.admit,raw,pos,'campaign',i,sent)
    reject(g.serialize,raw,pos,mode,i,b+b' ')
    reject(g.admit,raw,pos,mode,i,sent+b' ')
for r,price in p['prices'].items():
    rows=price['rows']
    assert g.reservations(raw,{k:Decimal(v-25) for k,v in rows.items()},1,dict.fromkeys(rows,Decimal(r)))==rows
def response():
    return dict(status=200,body_truncated=False,generated_ids=[1],json=dict(choices=[dict(finish_reason='stop',message=dict(content='test'))],usage=dict(completion_tokens=1)))
replies=[response() for _ in originals]
args=(raw,originals,replies,lambda *_:True)
assert g.run_cpu(*args)=='CPU stream only'
for bad in (dict(status=500),dict(body_truncated=True),dict(generated_ids=[2])):
    replies[8]=response()|bad
    reject(g.run_cpu,*args)
replies[8]=response()
replies[8]['json']['choices'][0]['finish_reason']='length'
reject(g.run_cpu,*args)
print('PASS 41 bodies, 164 mutations, two quotes and synthetic stream controls',g.PROFILE)
