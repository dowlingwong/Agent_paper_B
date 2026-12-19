"""Run from report root with the cleared add.62 harness as argv[1]."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

def read(rev, path):
    return subprocess.check_output(['git', 'show', rev + ':' + path])

def sha(data):
    return hashlib.sha256(data).hexdigest()

tip = '53839ac386a409d7df3a201233fda4c186c199e5'
main = '034b1556130db911437293a8224c0042faf62c81'
prediction = read(main, 'docs/r1/reports/b4f_20261219/PREDICTION_AND_ANALYSIS.md')
assert prediction == Path('reports/20261219-75-63/prediction.md').read_bytes()
print('prediction', sha(prediction))
path = 'r1/c3/b4f_analysis.py'
old = read('d008d6b11', path)
active = read('58b8a6fd757d9865387803da89e78023b11cbe28', path)
assert active == read(tip, path)
assert sha(active) == '526d2aecb933423c4068091446afcbc495f82b54b43de4c92e4e6fb48ea3e4fc'
assert sha(old).encode() in prediction and sha(active).encode() in prediction
print('historical', sha(old), 'active', sha(active))
for a,b in [(226,380),(419,435)]:
    excerpt = b'\n'.join(active.splitlines()[a-1:b])
    print(a,b,'verbatim',excerpt in prediction)
for task in 'digits_mlp openml_breast_w openml_climate openml_credit_approval openml_ionosphere openml_sonar tabular_mlp'.split():
    data = (Path(sys.argv[1]) / 'configs/nodes' / (task + '.yaml')).read_bytes()
    cfg = json.loads(data)
    print(task, cfg['metric_name'], cfg['metric_direction'], sha(data))
    assert cfg['metric_direction'] == 'maximize'
