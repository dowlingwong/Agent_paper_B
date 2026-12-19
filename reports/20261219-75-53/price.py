from pathlib import Path
import json,re,hashlib,math,collections
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
raw=Path('../20261219-75-addendum-23-r4-pass/receipt/result.json').read_bytes()
fixture=Path('../20261219-75-addendum-23-rehearsal/r4_job_files/replay_fixture.json').read_bytes()
ref=json.loads(Path('../20261219-75-51-reference/reference.json').read_bytes())
assert sha(raw)==ref['receipt_sha256'] and sha(fixture)==ref['fixture_sha256']
steps={s['trial_id']:s for s in json.loads(fixture)['steps']}
ex=json.loads(raw)['http_exchanges']
assert len(ex)==50 and all(e['ok'] and not e['body_truncated'] and e['status']==200 for e in ex)
counts=collections.Counter()
def unique(pairs):
    assert len(dict(pairs))==len(pairs)
    return dict(pairs)
for e in ex:
    if e['service']!='proposer':continue
    b=json.loads(e['body'])['choices'][0]
    assert b['finish_reason']=='stop'
    a=json.loads(b['message']['content'],object_pairs_hook=unique)
    assert set(a)==set('summary rationale objective param old_value new_value'.split()) and all(type(v)==str and v.strip() for v in a.values())
    counts['parse']+=1
    prompt=steps[e['trial_id']]['prompt']
    f=re.search('Editable values currently in (.*) \\(use exact names',prompt)[1]
    edits=dict(re.findall('^  (\\w+) = (\\S+)$',prompt.split('Prior trial memory:')[0],re.M))
    k,x,y=[a[i] for i in ('param','old_value','new_value')]
    assert edits[k]==x and k in ('C','ALPHA','LEARNING_RATE_INIT','MAX_ITER') and math.isfinite(float(y)) and 0<float(y)!=float(x)
    assert a['objective']==f'In {f}, change {k} from {x} to {y}. Edit only {f}.'
    counts['prompt_legal']+=1
    counts[e['mode']]+=1
assert counts['prompt_legal']==25
# All time entries in seconds. Integer rounding upwards.
def up(n,d):return (n+d-1)//d
def row(p,off):
    t=up((5615-off)*(100+p),100)
    w=t+25
    charges=[3024,364,364,364,up(4*174370+2*112391+4*14671+390403-274000,1000)+25+4244,120]+[w]*4
    import itertools
    ledger=list(itertools.accumulate(charges))
    total=ledger[-1]
    cap=up(total*1000,3600)
    return dict(pct=p,off=off,T=t,W=w,R=120,charges=charges,serial=ledger,total=total,cap_millihours=cap,increase_millihours=cap-7146,extra_seconds_ceiling=total-25725,without_checks=total-sum(charges[1:5]))
print(json.dumps(dict(receipt=sha(raw),fixture=sha(fixture),counts=counts,options=[row(p,o) for o in (274,0) for p in (10,25,50)]),indent=2))
