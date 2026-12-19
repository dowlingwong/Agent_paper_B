from pathlib import Path
import hashlib,json,math,subprocess
from decimal import Decimal as D
base='d6517e2a0c58350825453d7ad27b4b019f258134'
def sha(b):return hashlib.sha256(b).hexdigest()
prior=Path('../20261219-76-ada24')
seal=(prior/'seal.json').read_bytes()
index={}
for p,h in json.loads(seal)['inputs'].items():
    path=(prior/p).resolve()
    b=path.read_bytes()
    assert sha(b)==h
    name=path.name
    index[p]=[h,len(b)]
    if name.startswith(('D3C_PREDECLARATION','D3C_STAGE_RECORD')):
        lines=b.splitlines(keepends=True)
        n=718 if 'PREDECLARATION' in name else 280
        for label,part in [('first',lines[:n]),('rest',lines[n:])]:
            chunk=b''.join(part)
            assert len(chunk)<=60000
            Path(name+'.'+label+'.md').write_bytes(chunk)
        assert b==Path(name+'.first.md').read_bytes()+Path(name+'.rest.md').read_bytes()
    elif 'inherited-terms' in name or name.endswith('record-r8.json'):
        assert len(b)<=60000
        Path(name).write_bytes(b)
assert subprocess.check_output(['python3','-B','verify.py'],cwd=prior)==seal
row=math.ceil(D('8440.21'))*D(1)/3600
cost=D(math.ceil(row*1000000))/1000000
assert cost*38==D('89.099474')
print(320*4096/8380,cost*39)
Path('index.json').write_text(json.dumps(dict(base=base,seal=sha(seal),inputs=index),indent=2)+'\n')
