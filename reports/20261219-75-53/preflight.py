"""Development only. Fault injection into the recorded timing contract. No signals."""
import hashlib, json, subprocess, itertools
from pathlib import Path
assert __debug__
def sha(b):return hashlib.sha256(b).hexdigest()
def git(*args):return subprocess.check_output(['git',*args])
pins={}
for rev in 'ef':
    raw=Path('../20261219-4f-stage-record-r8'+rev+'.json').read_bytes()
    b=json.loads(raw)['effective_binding']
    commit=b['active_commit']
    for name,digest in b['code_files'].items():
        assert sha(git('show',commit+':'+name))==digest
    pins[rev]=dict(record=sha(raw),commit=commit,files=b['code_files'])
changed=git('diff','--name-only',pins['e']['commit'],pins['f']['commit']).decode().splitlines()
assert pins["e"]["files"].keys() < pins["f"]["files"].keys() and pins["f"]["files"].keys()-pins["e"]["files"].keys()=={"r1/c3/d3/adapter.py","r1/c3/accounting.py"}
delta=[k for k in pins['e']['files'] if pins['e']['files'][k]!=pins['f']['files'][k]]
assert set(delta)==set(changed)
ref=Path('../20261219-75-addendum-51/comparison.json').read_bytes()
assert len(json.loads(ref)['model_pins'])==14
# Inject delays in integer ms. Manager grace runs from dispatch, watchdog KILL is absolute.
# Observation includes restart/recovery. Blocking output is modelled by a delayed observer.
def test(T,path,jitter,kill_delay,drain,observe):
    F=(4+T)*1000
    term=F+jitter
    kill=(term if path=='scope' else F)+3000
    dead=kill+kill_delay
    clear=dead+drain
    seen=clear+observe
    charged=(seen+999)//1000+2
    fit=(term<=F+1000 and dead<=term+5000 and drain<=10000 and observe<=3000
         and seen<=term+18000 and charged<=T+25)
    return dict(T=T,path=path,term=term,kill=kill,dead=dead,clear=clear,seen=seen,charged_s=charged,fit=fit)
cases=[]
for T,path in itertools.product((95,5615),('scope','watchdog')):
    for fault,values in dict(limit=(1000,2000,10000,3000),dispatch_stall=(1001,2000,10000,3000),
        death_stall=(0,2001,10000,3000),driver_stall=(1000,2000,10001,3000),
        observer_restart=(1000,2000,10000,3001)).items():
        r=test(T,path,*values)
        assert r['fit']==(fault=='limit')
        cases.append(dict(fault=fault,**r))
print(json.dumps(dict(pins=pins,changed=changed,changed_pins=delta,comparison_sha=sha(ref),model_ms=cases),indent=2))
