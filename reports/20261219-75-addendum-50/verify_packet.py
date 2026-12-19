"""Verify 8f against published Git objects, without any execution or data access."""
from pathlib import Path
import hashlib
import json
import subprocess

HERE = Path(__file__).resolve().parent
REPORTS = HERE.parent
TIP = '58b8a6fd757d9865387803da89e78023b11cbe28'
PARENT = '05c32619037954906b051e211b664985bcca7269'
PRED = '78d5ccb3760ccbc856f146a1d757023b607a1614b17c2f56730031f44569ed6c'
RANGES = {'executor': [(111,140),(220,223),(506,561),(787,899),(1131,1299)],
          'runner': [(1038,1081),(1106,1136)], 'analysis': [(226,380),(419,435)], 'd3/adapter': [(476,479)], 'accounting': [(235,252)]}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(ref):
    return subprocess.check_output(['git', 'show', ref], cwd=HERE)


def quote():
    text = '### Search divergence and invalid endpoints · '+TIP+'\n'
    for name, spans in RANGES.items():
        path = 'r1/c3/'+('b4f_' if name in ('executor','runner','analysis') else '')+name+'.py'
        data = read(TIP+':'+path)
        for start, end in spans:
            text += f'\n{path}:{start}–{end} · SHA-256 {sha(data)}\n\n```python\n'
            text += ''.join(data.decode().splitlines(True)[start-1:end])+'```\n'
    return text


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('checks require normal interpreter')
    record = json.loads((REPORTS/'20261219-4f-stage-record-r8f.json').read_text())
    binding = record['effective_binding']
    assert binding['active_commit'] == TIP and record['record_revision']=='8f'
    assert read(TIP+'^:r1/c3/b4f_executor.py') == read(PARENT+':r1/c3/b4f_executor.py')
    assert subprocess.check_output(['git','rev-parse',TIP+'^'],cwd=HERE).decode().strip()==PARENT
    for path, digest in binding['code_files'].items():
        assert sha(read(TIP+':'+path)) == digest, path
    assert binding['code_files']['r1/c3/b4f_executor.py'] in read(TIP+':r1/c3/b4f_runner.py').decode()
    for ref in record['prediction_r3']:
        assert sha(read(ref)) == PRED
    assert record['prediction_sha256']==PRED and record['prediction_r4_pending']
    for path, digest in record['receipts'].items():
        assert sha((REPORTS/path).read_bytes())==digest, path
    assert (HERE/'search_divergence_quote.md').read_text()==quote()
    assert record['status']=='HOLD' and record['remaining_allowances']['effective_sha256']==sha(
        (REPORTS/'20261219-4f-remaining-allowances.json').read_bytes())
    print('PASS 8f',len(binding['code_files']),'code pins, both prediction copies, executor identity, verbatim quote, receipts and allowances. HOLD.')
