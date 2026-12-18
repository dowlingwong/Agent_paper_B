#!/home/dwong/anaconda3/bin/python3
"""Outcome-blind technical check for the §4A confirmation first start (compute/20261218-63).
Reads only batch/attempt metadata, public pair-check records and (via the pinned
script's own fallback_stop) fallback counts. Never prints metrics, increments,
kept/final values, ledger rows, worker logs or forecasts."""
import hashlib, json, os, sys, time, socket, subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(os.environ.get('A4_ROOT', '/var/tmp/pbc-20261218-59-a4c'))
PIN_FIRST = ROOT / 'pins-first-pair.json'
HARNESS = Path('/ceph/dwong/pbc-20261216-16-a4/harness')
PYDEPS = Path('/ceph/dwong/pbc-20261216-16-a4/pydeps')
AS_OF = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())

def sha(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()

def load(p):
    return json.loads(Path(p).read_text())

def utc_parse(s):
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=None)

INTENT_KEYS = ('schema','status','out_dir','manifest_path','manifest_sha256','attempt','stage','arm','campaign_id','task','start_seed','repetition','W','llm_cap','verify_runs','verify_seed_base','arm_order','audit_seeds','job_id','binding','started_utc')
TERM_KEYS = ('schema','status','retry_allowed','stop_class','error','out_dir','manifest_path','manifest_sha256','attempt','stage','arm','campaign_id','task','start_seed','repetition','job_id','spending_reconciled','spending','exposure','scientific_exposure','scientific_access','early_final_error','memory_mode','W','llm_cap','verify_runs','verify_seed_base','arm_order','audit_seeds','binding','start_files_sha256','prediction_ledger_sha256','completed_utc','campaign_dir','chunk_dir','records_written','decide_calls','ledger_entries','shadow_records','ledger_sha256','forecast_ledger_sha256','harness_ledger_sha256','shadow_sha256','events_sha256','runs_sha256','final_snapshot_sha256','campaign_sha256','chunk_summary_sha256','chunk_sha256','chunk_sums_sha256')
DIGEST_KEYS = ('start_files_sha256','prediction_ledger_sha256','forecast_ledger_sha256','ledger_sha256','harness_ledger_sha256','shadow_sha256','events_sha256','runs_sha256','final_snapshot_sha256','campaign_sha256','chunk_summary_sha256','chunk_sha256','chunk_sums_sha256')
FORBIDDEN_PUBLIC_KEYS = frozenset({
    'metric','metrics','parsed_metrics','accuracy','val_accuracy','test_accuracy','loss','val_loss',
    'test_loss','score','fitness','increment','value','reward','final_value','kept_value','final_metric',
    'metric_value','validation_score','heldout_score','outcome','outcomes','y','gain','final_gain',
})

out = {'task': 'compute/20261218-63', 'checked_utc': AS_OF, 'host': socket.gethostname(), 'root': str(ROOT), 'checks': {}, 'failures': []}

def check(name, cond, detail=None):
    out['checks'][name] = {'ok': bool(cond), 'detail': detail}
    if not cond:
        out['failures'].append(name)
    return bool(cond)

pins = load(PIN_FIRST)
out['pins_first_pair_sha256'] = sha(PIN_FIRST)
out['pins_code_commit'] = pins.get('code_commit')
out['pins_first_pair_campaign_ids'] = pins.get('first_pair_campaign_ids')
check('pins_first_pair_sha', out['pins_first_pair_sha256'] == '28c0a90ba59289f02ece14638e3d5b08575ec3ee65646a8f201126b80015e582', out['pins_first_pair_sha256'])
check('pins_code_commit', out['pins_code_commit'] == 'e968cc0e555d6523a2ddc6740758e28b41d6cbe7', out['pins_code_commit'])
check('pins_first_ids', pins.get('first_pair_campaign_ids') == ['digits_mlp__s11100001:F','digits_mlp__s11100001:L','digits_mlp__s11100001:X'], pins.get('first_pair_campaign_ids'))

br_path = ROOT / 'batch-output' / 'batch_result.json'
br = load(br_path)
out['batch_result_sha256'] = sha(br_path)
out['batch_result'] = {k: br.get(k) for k in ('schema','status','stop_reason','campaigns_total','campaigns_completed','campaigns_stopped','attempts_run','usage','limits','usage_notes','acknowledged_stops','science_decisions','admissible_campaign_ids','last_campaign','pair_checks','roster_sha256','pins_sha256','service_waits','launcher_job_id','pair_hours_before','pair_hours_state')}
cids = sorted(set(str(x).split(':', 1)[0] for x in (pins.get('first_pair_campaign_ids') or br.get('admissible_campaign_ids') or [])))
out['campaign_ids'] = cids
attempts = []
for cid in cids:
    adir_root = ROOT / 'batch-output' / 'attempts' / cid
    if not adir_root.is_dir():
        continue
    for arm_dir in sorted(adir_root.iterdir()):
        if not arm_dir.is_dir():
            continue
        adirs = sorted([p for p in arm_dir.iterdir() if p.is_dir() and p.name.startswith('attempt-')])
        if not adirs:
            continue
        adir = adirs[-1]
        ip = adir / 'intent.json'; tp = adir / 'terminal.json'
        rec = {'campaign_id': cid, 'arm': arm_dir.name, 'attempt_dir_name': adir.name, 'attempt_dir': str(adir)}
        it = load(ip); tm = load(tp)
        rec['intent'] = {k: it.get(k) for k in INTENT_KEYS if k in it}
        rec['terminal'] = {k: tm.get(k) for k in TERM_KEYS if k in tm}
        rec['intent_sha256'] = sha(ip); rec['terminal_sha256'] = sha(tp)
        rec['digests'] = {k: tm.get(k) for k in DIGEST_KEYS}
        if it.get('started_utc') and tm.get('completed_utc'):
            rec['wall_seconds'] = (utc_parse(tm['completed_utc']) - utc_parse(it['started_utc'])).total_seconds()
        rec['all_attempt_dirs'] = [p.name for p in adirs]
        attempts.append(rec)
out['attempts'] = attempts
pc_dir = ROOT / 'batch-output' / 'pair-checks'
pcs = []
if pc_dir.is_dir():
    for p in sorted(pc_dir.glob('*.json')):
        d = load(p)
        pcs.append({'file': p.name, 'sha256': sha(p), 'schema': d.get('schema'), 'campaign_id': d.get('campaign_id'), 'task': d.get('task'), 'start_seed': d.get('start_seed'), 'arms': d.get('arms'), 'status': d.get('status')})
out['public_pair_checks'] = pcs

# Public-file metric scan (keys only; no values).
def keys_of(obj, prefix=''):
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.append((prefix + str(k)))
            found.extend(keys_of(v, prefix + str(k) + '.'))
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:50]):
            found.extend(keys_of(v, prefix + f'[{i}].'))
    return found

pub_files = [br_path] + sorted(pc_dir.glob('*.json')) if pc_dir.is_dir() else [br_path]
for extra in sorted((ROOT / 'durable-copy' / 'pairs').glob('*.json')) if (ROOT / 'durable-copy' / 'pairs').is_dir() else []:
    pub_files.append(extra)
pub_hits = []
for p in pub_files:
    try:
        d = load(p)
    except Exception:
        continue
    for key in keys_of(d):
        leaf = key.split('.')[-1].split('[')[-1].rstrip(']')
        if leaf.lower() in FORBIDDEN_PUBLIC_KEYS:
            pub_hits.append({'file': str(p.relative_to(ROOT)), 'key': key})
out['public_metric_scan'] = {'files_scanned': [str(p.relative_to(ROOT)) for p in pub_files], 'forbidden_key_hits': pub_hits}
check('no_metric_keys_in_public_files', not pub_hits, out['public_metric_scan'])

check('batch_result_COMPLETE', br.get('status') == 'COMPLETE' and br.get('campaigns_total') == 3 and br.get('campaigns_completed') == 3 and br.get('attempts_run') == 3 and br.get('stop_reason') is None, {k: br.get(k) for k in ('status','campaigns_total','campaigns_completed','attempts_run','stop_reason')})
check('no_stops_or_science_decisions', not (br.get('acknowledged_stops') or []) and not (br.get('science_decisions') or []) and not (br.get('usage_notes') or []), {'acknowledged_stops': br.get('acknowledged_stops'), 'science_decisions_len': len(br.get('science_decisions') or []), 'usage_notes_len': len(br.get('usage_notes') or [])})
terms = [a['terminal'] for a in attempts]
check('three_attempts_present', len(attempts) == 3 and sorted(a['arm'] for a in attempts) == ['F','L','X'], {'attempts': [a['arm'] for a in attempts]})
check('first_attempts_only', all(a['all_attempt_dirs'] == ['attempt-01'] for a in attempts), {a['arm']: a['all_attempt_dirs'] for a in attempts})
check('three_terminal_COMPLETE', len(terms) == 3 and all(t.get('status') == 'COMPLETE' and t.get('retry_allowed') is False for t in terms), {'statuses': [t.get('status') for t in terms], 'retry_allowed': [t.get('retry_allowed') for t in terms]})

pc_ok = (len(pcs) == 1 and pcs[0].get('status') == 'pass' and pcs[0].get('campaign_id') == 'digits_mlp__s11100001'
         and set(pcs[0].get('arms') or []) == {'F','X','L'}
         and len(br.get('pair_checks') or []) == 1 and (br.get('pair_checks') or [{}])[0].get('status') == 'pass')
out['pairwise_comparisons'] = {'arms': pcs[0].get('arms') if pcs else None, 'pair_count': 3, 'public_status': pcs[0].get('status') if pcs else None}
check('pair_check_public_pass', pc_ok, {'public': [{'campaign_id': x.get('campaign_id'),'status': x.get('status'),'arms': x.get('arms')} for x in pcs], 'batch_pair_checks': br.get('pair_checks')})

usage = br.get('usage') or {}; limits = br.get('limits') or {}
per = []
for a in attempts:
    t = a['terminal']; sp = t.get('spending') or {}; ex = t.get('exposure') or {}
    per.append({'arm': a['arm'], 'campaign_id': a['campaign_id'], 'status': t.get('status'), 'W': t.get('W'), 'llm_cap': t.get('llm_cap'), 'worker_runs': sp.get('worker_runs'), 'manager_requests': sp.get('manager_requests'), 'spending_reconciled': t.get('spending_reconciled'), 'reconciled_spending': sp.get('reconciled'), 'reconciled_checks': sp.get('reconciled_checks'), 'records_written': t.get('records_written'), 'decide_calls': t.get('decide_calls'), 'exposure': {k: ex.get(k) for k in ('known','prompts_sent','model_replies','worker_results','scientific_exposure','scientific_access')}, 'wall_seconds': a.get('wall_seconds'), 'started_utc': a['intent'].get('started_utc'), 'completed_utc': t.get('completed_utc')})
out['per_campaign_counts'] = per
sum_runs = sum(p['worker_runs'] or 0 for p in per); sum_req = sum(p['manager_requests'] or 0 for p in per)
sum_ok = (len(per) == 3 and all((p['worker_runs'] or 0) <= (p['W'] or 0) and (p['manager_requests'] or 0) <= (p['llm_cap'] or 0) for p in per))
out['count_checks'] = {
 'per_campaign_within_W_and_llm_cap': sum_ok,
 'sum_terminal_runs': sum_runs, 'sum_terminal_requests': sum_req,
 'batch_usage_charged_runs_first': usage.get('charged_runs_first'), 'batch_usage_manager_requests_first': usage.get('manager_requests_first'),
 'batch_usage_charged_runs_retry': usage.get('charged_runs_retry'), 'batch_usage_manager_requests_retry': usage.get('manager_requests_retry'),
 'sum_matches_batch_runs': sum_runs == usage.get('charged_runs_first'),
 'sum_matches_batch_requests': sum_req == usage.get('manager_requests_first'),
 'retries_zero': usage.get('charged_runs_retry') == 0 and usage.get('manager_requests_retry') == 0,
 'limits_from_batch': limits, 'limits_from_pins': pins.get('limits'),
 'below_limits': (sum_runs <= (limits.get('charged_runs_first') or 0) and sum_req <= (limits.get('manager_requests_first') or 0)),
 'pair_hours_first': usage.get('pair_hours_first'), 'pair_hours_retry': usage.get('pair_hours_retry'),
 'pair_hours_limit': (pins.get('limits') or {}).get('pair_hours_first', 0) + (pins.get('limits') or {}).get('pair_hours_retry', 0),
 'pair_hours_below_limit': float(usage.get('pair_hours_first') or 0) + float(usage.get('pair_hours_retry') or 0) <= float((pins.get('limits') or {}).get('pair_hours_first', 0)) + float((pins.get('limits') or {}).get('pair_hours_retry', 0)),
}
check('counts_reconciled_and_within_limits', sum_ok and out['count_checks']['sum_matches_batch_runs'] and out['count_checks']['sum_matches_batch_requests'] and out['count_checks']['retries_zero'] and out['count_checks']['below_limits'] and out['count_checks']['pair_hours_below_limit'] and all(p['spending_reconciled'] is True and p['reconciled_spending'] is True for p in per), out['count_checks'])

for pth in (str(ROOT / 'src'), str(PYDEPS), str(HARNESS / 'src')):
    if pth not in sys.path:
        sys.path.insert(0, pth)
os.environ.setdefault('AR_HARNESS_ROOT', str(HARNESS)); os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
try:
    from r1.c3 import d3_sidecar as DS
    streams = []; per_c = []; event_paths = {}
    for a in attempts:
        cid = a['campaign_id']
        cdir = Path(a['terminal'].get('chunk_dir') or '') / 'campaigns' / cid
        ep = cdir / 'events.jsonl'
        event_paths[a['arm']] = str(ep)
        rows = []
        with open(ep, 'r', encoding='utf-8') as fh:
            for line in fh:
                if line.strip():
                    rows.append(json.loads(line))
        streams.append(rows)
        v = DS.fallback_stop([rows])
        per_c.append({'arm': a['arm'], 'verdict': v})
    verdict = DS.fallback_stop(streams)
    out['fallback_check'] = {'ok': True, 'verdict': verdict, 'per_campaign': per_c, 'event_paths': event_paths, 'source': 'r1.c3.d3_sidecar.fallback_stop (counts only)'}
    check('fallback_not_stop', verdict.get('stop') is False and verdict.get('fallbacks', 0) * 100 <= verdict.get('forecasts', 0), verdict)
except Exception as exc:
    out['fallback_check'] = {'ok': False, 'error': f'{type(exc).__name__}: {exc}'}
    check('fallback_not_stop', False, out['fallback_check'])

all_dig_ok = all(a['digests'].get(k) and isinstance(a['digests'].get(k), str) and len(a['digests'][k]) == 64 for a in attempts for k in DIGEST_KEYS)
out['terminal_digest_fields'] = [{'arm': a['arm'], 'campaign_id': a['campaign_id'], 'digests': a['digests']} for a in attempts]
check('terminal_digest_fields_present', all_dig_ok, {'keys': list(DIGEST_KEYS)})

dc_script = str(ROOT / 'scripts' / 'durable_copy.py')
src_rec = {}; src_vl = {}
for cid in cids:
    rp = ROOT / 'durable-copy' / 'pairs' / f'{cid}.json'
    lp = ROOT / 'durable-copy' / 'pairs' / f'{cid}.sha256'
    r = {'receipt_exists': rp.is_file(), 'list_exists': lp.is_file()}
    if rp.is_file():
        d = load(rp); r['receipt_sha256'] = sha(rp)
        r['receipt'] = {k: d.get(k) for k in ('schema','status','campaign_id','arms','digest_list_path','digest_list_sha256','filelist_path','filelist_sha256','file_count','inventory_sha256','inventory_count','verified_utc')}
    if lp.is_file():
        r['list_sha256'] = sha(lp); r['list_count'] = len([l for l in lp.read_text().splitlines() if l.strip()])
    src_rec[cid] = r
    pr = subprocess.run(['/usr/bin/python3', '-B', dc_script, 'verify-list', '--root', str(ROOT), '--list', f'durable-copy/pairs/{cid}.sha256'], capture_output=True, text=True, timeout=300)
    item = {'rc': pr.returncode}
    try:
        item['verify'] = json.loads(pr.stdout.strip())
    except Exception:
        item['verify_raw'] = pr.stdout[-400:]
    src_vl[cid] = item
out['source_pair_receipts'] = src_rec
out['source_verify_lists'] = src_vl
check('source_copy_receipt_verified', all(v.get('receipt', {}).get('status') == 'verified' and set(v.get('receipt', {}).get('arms') or []) == {'F','X','L'} for v in src_rec.values()) and all(v.get('rc') == 0 and (v.get('verify') or {}).get('ok') is True for v in src_vl.values()), {'receipts': src_rec, 'verify': src_vl})
out['ok'] = all(c['ok'] for c in out['checks'].values())
print(json.dumps(out, indent=1, sort_keys=True))
