"""Upper counts, no access to examples or label contents."""
import json, hashlib, subprocess
assert __debug__
base="7ad7f3c7f64092a236232bfb9fbd881eb62f5652:reports/20261216-12-fold-bundle/counts/"
def read(name):
    raw=subprocess.check_output(["git","show",base+name+".json"])
    print(name,hashlib.sha256(raw).hexdigest())
    return json.loads(raw)
a=read('l1_counts')
b=read('fold_inputs_counts')['folds']
assert len(b)==3
labels=0
for row in a['input_hashes']:
    r=row['labels']
    assert r['evaluation_rows']==0
    print(r['source'], r['label_rows'],r['label_block_sha256'],r['receipt_sha256'])
    labels+=r['label_rows']
for name,n in [('row_counts',sum(t['edits'] for t in a['tasks'].values())),('soft_row_counts',labels)]:
    assert all(sum(f[name].values())==n for f in b.values())
    assert sum(f[name]['heldout'] for f in b.values())==n
    print(name,n,'updates per epoch <=',(n+15)//16,'five epochs <=',5*((n+15)//16))
