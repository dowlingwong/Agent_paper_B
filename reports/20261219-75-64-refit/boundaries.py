"""Development only. Extract released functions without importing runtime services."""
import ast, hashlib, subprocess
import numpy as np
from types import SimpleNamespace
P='58b8a6fd757d9865387803da89e78023b11cbe28'
def source(name):
    raw=subprocess.check_output(['git','show',P+':r1/'+name+'.py'])
    print(name,hashlib.sha256(raw).hexdigest())
    return raw
def function(raw,name,scope):
    node=next(n for n in ast.walk(ast.parse(raw)) if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),name,'exec'),scope)
    return scope[name]
r={}
exec(compile(source('c3/rules'),'rules','exec'),r)
m={'np':np}
raw=source('c3/train/metrics')
for name in ('_arr','_log_softmax','fit_temperature'):
    function(raw,name,m)
T=m['fit_temperature'](np.zeros((2,12)),np.full((2,12),1/12))
print('flat CE returned',T,'required',0.05)
assert T>19.99
adj=lambda x:[np.nextafter(x,-np.inf),x,np.nextafter(x,np.inf)]
args=(.2,.25,1.,1.)
v=r['proposal_value'](*args)
assert [bool(r['execute'](*args,g)) for g in adj(v)]==[True,True,False]
for mu in (.25,-.25):
    assert [bool(r['keep'](d,mu,1.,1.)) for d in adj(-mu)]==[False,False,True]
kg=next(n for n in ast.parse(source('theory/acceptance')).body if isinstance(n,ast.ClassDef) and n.name=='KGIndexPolicy')
decide=function(ast.unparse(kg),'decide',{'verify_voi':lambda x,*args:x})
policy=SimpleNamespace(g=.1,r=2,nn=None,policy='vary')
assert [decide(policy,x,4) for x in adj(.4)]==['continue','continue','verify']
assert decide(policy,.5,3)=='continue'
for f in ('control','d3_sidecar','d3_controllers','a4_live_binding','b4f_executor','train/serialize','train/types','train/trainer'):
    source('c3/'+f)
print('PASS synthetic comparator checks')
