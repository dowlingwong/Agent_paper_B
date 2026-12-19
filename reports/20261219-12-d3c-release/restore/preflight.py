from r1.c3.sgd_dl_restore import seeds
from r1.c3.dacbench_screen import exclusions,check_seeds,allocation
import numpy as np, json, hashlib
ss=[seeds(i) for i in [0,1]]
full=[v for s in ss for v in [s['init'],*s['orders']]]
narrow=[v & 0xFFFFFFFF for v in full]
bounds=exclusions()
data=np.array(full+narrow,dtype=">u8")
check_seeds(data.copy(),bounds)
other=np.fromiter(allocation(),dtype='>u8')
assert len(other)==8021776
assert not np.intersect1d(data,other).size
print(json.dumps(dict(seeds=ss,low32=narrow,bounds=len(bounds),B_ledger=hashlib.sha256(other).hexdigest(),B_total=len(other),collisions=0,forecast=hashlib.sha256(open("docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md","rb").read()).hexdigest()),sort_keys=True))
