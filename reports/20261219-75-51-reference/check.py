import hashlib, json
from pathlib import Path
assert __debug__
root = Path(__file__).resolve().parents[1]
job = root/'20261219-75-addendum-23-rehearsal/r4_job_files'
receipt = root/'20261219-75-addendum-23-r4-pass/receipt/result.json'
def sha(b):
    return hashlib.sha256(b).hexdigest()
raw = (job/'replay_fixture.json').read_bytes()
assert sha(raw) == '0048b8843eb88589407cbd6b066b289943eac87c0215ab0c7646e280a99e2cc4'
assert sha((job/'replay75.py').read_bytes()) == 'd0aa7e6ce067cce1fba8c0cfef7200cdd1f1d7d3dcc73e23e39f7478f5961f79'
j = json.loads(receipt.read_bytes())
assert j['status']=='PASS' and j['fixture_sha256']==sha(raw)
steps = json.loads(raw)['steps']
assert len(steps)==len(j['fixture']['steps'])==8
rows = []
for s,t in zip(steps,j['fixture']['steps']):
    for key in ('seed','trial_id','sidecar_state_sha256','sidecar_proposal_sha256'):
        assert s[key]==t[key]
    assert sha(s['prompt'].encode())==s['prompt_sha256']
    assert sha(s['sidecar_state'].encode())==s['sidecar_state_sha256']
    rows.append({k:s[k] for k in ('trial_id','seed','prompt_sha256','sidecar_state_sha256','sidecar_proposal_sha256')})
ex = j['http_exchanges']
assert len(ex)==50 and all(e['ok'] and not e['body_truncated'] for e in ex)
for service in ['proposer','sidecar']:
    isolated = [e for e in ex if e['mode']=='isolated_'+service]
    assert len(isolated)==8
    for r,e in zip(rows,isolated):
        assert r['trial_id']==e['trial_id']
        b = json.loads(e['body'])
        r[service+'_body_sha256']=sha(e['body'].encode())
        if service=='proposer':
            r['content_sha256']=sha(b['choices'][0]['message']['content'].encode())
            r['usage']=b['usage']
            assert 'tokens' not in b['choices'][0] and not b['choices'][0].get('logprobs')
assert len(j['decision_checks'])==16
assert all(v['ledger_match'] and v['decisions_match'] for v in j['decision_checks'].values())
print(json.dumps(dict(receipt_sha256=sha(receipt.read_bytes()),fixture_sha256=sha(raw),steps=rows),indent=2))
