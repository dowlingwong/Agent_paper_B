import json,hashlib,sys
from pathlib import Path
root=Path(sys.argv[1]); checks=json.load(open(sys.argv[2]))
def file_sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def tree_sha(d):
    fs=sorted(p for p in d.rglob('*') if p.is_file())
    h=hashlib.sha256()
    for p in fs:
        h.update(f"{p.relative_to(d).as_posix()}\0{file_sha(p)}\n".encode())
    return h.hexdigest()
bad=0; ok=0; missing=0
for c in checks:
    p=root/c['path']
    if not p.exists(): print('MISSING',c['arm'],c['kind'],c['path']); missing+=1; continue
    got=tree_sha(p) if p.is_dir() else file_sha(p)
    if got!=c['sha256']: print('MISMATCH',c['arm'],c['kind'],c['path'],got); bad+=1
    else: ok+=1
print(f'SUMMARY ok={ok} bad={bad} missing={missing} total={len(checks)}')
sys.exit(1 if bad or missing else 0)
