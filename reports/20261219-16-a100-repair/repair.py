from pathlib import Path, PurePosixPath
import hashlib, json, os, tarfile, io, copy
def sha(data):
    return hashlib.sha256(data).hexdigest()
here=Path('/tmp/pbc-75-check-WePzKD')
old=Path('/tmp/pbc-20261219-75-a100/support.tar')
manifest=here/'source.sha256'
assert sha(manifest.read_bytes())=='692845bb47740a8a162adc86c2534e3dc084b864b06b48979f71260245d7e4ad'
assert sha(old.read_bytes())=='60ccabd6b1bf61ede58de59903fa928997f599830117e7815221f70751200ed5'
rows={p:d for d,p in (s.split('  ',1) for s in manifest.read_text().splitlines())}
assert len(rows)==21
a='/ceph/dwong/paperb_arms_frozen_20261208/'
q='/work/dwong/paperb/work/trackp-p4-cluster-20261125/T4_stage_kev-4b/models/'
expected={p[len(a):]:d for p,d in rows.items() if p.startswith(a+'artefacts/')}
assert len(expected)==7
arm='artefacts/out/trackp-p4-p2-a5-20261206-a/full/pooled/kev-4b-lr0.0001-s0/attempt-02/'
assert sum(x.startswith(arm+'stage_s/best/') for x in expected)==5
assert arm+'calibrated/temperature.json' in expected
assert 'artefacts/docs/r1/reports/trackp_p4_arm_pins_20261207/full/kev-4b.json' in expected
qsmall={p[len(q):]:d for p,d in rows.items() if p.startswith(q) and not p.endswith('.safetensors')}
assert len(qsmall)==11
def good(n):
    p=PurePosixPath(n)
    return not p.is_absolute() and not set(p.parts).intersection({'.git','..','__pycache__'}) and str(p)==n and '\n' not in n
new=Path('support.tar')
items={}
def write(out,n,data,mode):
    assert good(n) and n not in items, n
    info=tarfile.TarInfo(n)
    info.size=len(data)
    info.mode=0o755 if mode & 0o111 else 0o644
    out.addfile(info,io.BytesIO(data))
    items[n]=sha(data)
with tarfile.open(new,'x',format=tarfile.PAX_FORMAT) as out:
    with tarfile.open(old) as src:
        for m in src:
            n=m.name
            if not m.isfile() or not good(n) or n.endswith(('.pyc','.pyo')): continue
            if n.startswith('r1/') and not n.startswith('r1/tests/'):
                target='src/'+n
            elif n.startswith('docs/'):
                target='src/'+n
            elif n in qsmall or n=='pins-full.json' or n.startswith(('harness/src/','pydeps/')) or n=='harness/pyproject.toml':
                target=n
            else:
                continue
            write(out,target,src.extractfile(m).read(),m.mode)
    g5=Path("g5_features.py").read_bytes()
    assert sha(g5)=="b857da4026b7f354b56114f898fd356d4d4cd3960b1f9187e214e4c4f5f8d047"
    write(out,'src/sweep2/t1_tasl/g5_features.py',g5,0o644)
    for name,d in sorted(expected.items()):
        p=Path(a+name)
        assert not p.is_symlink() and p.is_file()
        data=p.read_bytes()
        assert sha(data)==d
        write(out,name,data,0o644)
assert all(items[n]==h for n,h in {**expected,**qsmall}.items())
assert not any(x.startswith(('r1/','docs/','harness/.git/')) for x in items)
pins='src/docs/r1/proposals/d3c_sidecar_20261211/DEPLOYMENT_PINS.json'
assert items[pins]=='8f507a54d4b79459236667b65a15db96ba12bbf49705177c508960143f21ffcd',items.get(pins)
assert items['src/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md']=='4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178'
with tarfile.open(new) as src:
    cfg=json.load(src.extractfile(pins))
    assert all(items['src/'+n]==h for n,h in cfg['code'].items())
    assert items['src/r1/scripts/configs/trackp_ada_v1.json']==cfg['a5']['host_config_sha256']
    assert items['harness/src/autoresearch/__init__.py']
    assert items['pydeps/kev/__init__.py']
    assert items['src/r1/c3/train/registry.yaml']
    assert items['src/r1/harness.py']
    assert items['pins-full.json']
    assert all(sha(src.extractfile(n).read())==d for n,d in items.items())
Path('members.sha256').write_text(''.join(f'{d}  {n}\n' for n,d in sorted(items.items())))
print('PASS',len(items),'sha-verified members, 7 A5 files, 11 Qwen metadata, archiving',new.stat().st_size)
