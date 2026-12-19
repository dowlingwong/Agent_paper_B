import os,subprocess,sys
import probe75 as p
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
u='GPU-12345678-9abc-4def-8abc-123456789abc'
def fails(f,*a):
    try:
        f(*a)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError):
        return
    raise AssertionError(a)
for cv,x in [(u,[]),('',[u]),('0',[u]),(u+','+u,[u]),(u,['GPU-12345679']),(u,[u+','+u]),(u,[u,'GPU-98765432'])]:
    fails(p.assigned,cv,x)
assert p.assigned(u,[u,u[:12]])==u
with TemporaryDirectory() as tmp:
    p.OUT=Path(tmp)
    with patch.dict(os.environ,{'CUDA_VISIBLE_DEVICES':u},clear=True),patch.object(p,'trial',side_effect=AssertionError) as trial:
        assert p.main()==2 and not trial.called
        assert 'missing independent AssignedGPUs' in (p.OUT/'result.json').read_text()
q=subprocess.Popen([sys.executable,'-c','pass'])
q.wait()
assert not p.wait_health('http://127.0.0.1:1',q)['ok']
p.DATA['services']['sidecar']={'health':{'json':{'version':'v'}}}
def row(ps):
    return {'ok':True,'status':200,'json':{'digest':p.SIDECAR_DIGEST,'version':'v','probs':ps}}
for ps in [[],[0]*12,[1]*11,[float('nan')]*12,[float('inf')]+[0]*11,[-1,2]+[0]*10,[False]*12]:
    fails(p.valid,'sidecar',row(ps))
p.valid('sidecar',row([1/12]*12))
fails(p.valid,'sidecar',{'ok':False})
fails(p.valid,'proposer',{'ok':True,'status':200,'json':{'choices':[]}})
assert not any('os.kill(' in l for l in Path('probe75.py').read_text().splitlines())
print('PASS: assignment refusal, no launch on failure, early child exit, empty and invalid responses, valid probabilities')
