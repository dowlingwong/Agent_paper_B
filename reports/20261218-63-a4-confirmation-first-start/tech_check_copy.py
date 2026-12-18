#!/home/dwong/anaconda3/bin/python3
"""Outcome-blind durable-copy metadata check on the confirmation copy root B."""
import hashlib, json, os, sys, time, socket, subprocess
from pathlib import Path

ROOT = Path(os.environ.get('A4_ROOT', '/work/dwong/pbc-20261218-59-a4c/campaign-copy'))
AS_OF = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
CIDS = ['digits_mlp__s11100001']

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def load(p):
    return json.loads(Path(p).read_text())

out = {'task': 'compute/20261218-63', 'checked_utc': AS_OF, 'host': socket.gethostname(), 'root': str(ROOT), 'campaign_ids': CIDS, 'ok': True}
dc_script = str(ROOT / 'scripts' / 'durable_copy.py')
pair_receipts = {}; verify_lists = {}
for cid in CIDS:
    rp = ROOT / 'durable-copy' / 'pairs' / f'{cid}.json'
    lp = ROOT / 'durable-copy' / 'pairs' / f'{cid}.sha256'
    r = {'receipt_exists': rp.is_file(), 'list_exists': lp.is_file()}
    if rp.is_file():
        d = load(rp); r['receipt_sha256'] = sha(rp)
        r['receipt'] = {k: d.get(k) for k in ('schema','status','campaign_id','arms','digest_list_path','digest_list_sha256','filelist_path','filelist_sha256','file_count','inventory_sha256','inventory_count','verified_utc')}
    if lp.is_file():
        r['list_sha256'] = sha(lp); r['list_count'] = len([l for l in lp.read_text().splitlines() if l.strip()])
    pair_receipts[cid] = r
    pr = subprocess.run(['/usr/bin/python3', '-B', dc_script, 'verify-list', '--root', str(ROOT), '--list', f'durable-copy/pairs/{cid}.sha256'], capture_output=True, text=True, timeout=300)
    item = {'rc': pr.returncode}
    try:
        item['verify'] = json.loads(pr.stdout.strip())
    except Exception:
        item['verify_raw'] = pr.stdout[-400:]
    verify_lists[cid] = item
out['pair_receipts'] = pair_receipts
out['verify_lists'] = verify_lists
lf = subprocess.run(['/usr/bin/python3', '-B', dc_script, 'list-finished', '--root', str(ROOT)], capture_output=True, text=True, timeout=300)
out['list_finished_rc'] = lf.returncode
try:
    out['list_finished'] = json.loads(lf.stdout.strip())
except Exception:
    out['list_finished_raw'] = lf.stdout[-400:]
checks = {
    'receipts_verified_with_three_arms': all(r.get('receipt', {}).get('status') == 'verified' and set(r.get('receipt', {}).get('arms') or []) == {'F','X','L'} for r in pair_receipts.values()),
    'verify_lists_ok': all(v.get('rc') == 0 and (v.get('verify') or {}).get('ok') is True for v in verify_lists.values()),
    'list_finished_ok': lf.returncode == 0 and isinstance(out.get('list_finished'), dict),
}
out['checks'] = checks
out['ok'] = all(checks.values())
print(json.dumps(out, indent=1, sort_keys=True))
