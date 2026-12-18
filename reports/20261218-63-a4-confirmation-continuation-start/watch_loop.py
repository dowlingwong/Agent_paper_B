#!/usr/bin/python3
"""Detached host-tmux watcher for the §4A confirmation continuation (compute/20261218-63 addendum 2).
Runs on deepthought2. Writes only metadata: return code, COMPLETE attempts, pair checks,
verified copies, pair-hours used, service scope/alive, free memory and last verified campaign.
Never reads campaign logs, ledgers, outputs or values."""
import json, time, subprocess, sys
from pathlib import Path

ROOT = Path('/var/tmp/pbc-20261218-59-a4c')
LOG = Path('/var/tmp/pbc-20261218-63-work-a/logs')
PY = '/usr/bin/python3'
PROP_UUID = 'GPU-201a1f72-1bae-43dc-5e34-2b35cdc9daaa'
SIDE_UUID = 'GPU-6db8ffb7-36c1-59b6-8106-43d8851b2279'


def now():
    return time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())


def sh(cmd, timeout=300):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout.strip(), p.stderr.strip()
    except Exception as exc:
        return 125, '', f'{type(exc).__name__}: {exc}'


def complete_and_status():
    latest = {}
    attempts = ROOT / 'batch-output' / 'attempts'
    if attempts.is_dir():
        for cdir in sorted(p for p in attempts.iterdir() if p.is_dir()):
            for adir in sorted(p for p in cdir.iterdir() if p.is_dir()):
                nums = []
                for att in sorted(p for p in adir.iterdir() if p.is_dir() and p.name.startswith('attempt-')):
                    try:
                        nums.append((int(att.name.split('-', 1)[1]), att))
                    except ValueError:
                        pass
                if nums:
                    num, att = max(nums)
                    tp = att / 'terminal.json'
                    st = None
                    try:
                        st = json.loads(tp.read_text()).get('status') if tp.is_file() else None
                    except Exception:
                        st = None
                    latest[(cdir.name, adir.name)] = (num, st)
    complete = sum(1 for v in latest.values() if v[1] == 'COMPLETE')
    stops = sum(1 for v in latest.values() if v[1] in ('STOP', 'INFRASTRUCTURE_STOP', 'BUDGET_STOP'))
    retried = sum(1 for v in latest.values() if v[0] > 1)
    return complete, stops, retried, len(latest)


def pair_checks():
    pc = ROOT / 'batch-output' / 'pair-checks'
    passed = 0
    nonpass = 0
    if pc.is_dir():
        for p in pc.glob('*.json'):
            try:
                st = json.loads(p.read_text()).get('status')
            except Exception:
                st = 'unreadable'
            if st == 'pass':
                passed += 1
            else:
                nonpass += 1
    return passed, nonpass


def verified_pairs():
    rc, so, se = sh([PY, '-B', str(ROOT / 'scripts' / 'durable_copy.py'),
                     'list-finished', '--root', str(ROOT)], timeout=300)
    if rc != 0:
        return None, None
    try:
        d = json.loads(so)
    except Exception:
        return None, None
    rows = [r for r in (d.get('finished') or []) if r.get('verified') is True]
    last = max((r.get('campaign_id') for r in rows), default=None)
    return len(rows), last


def pair_hours():
    try:
        sys.path.insert(0, str(ROOT))
        import a4_job as AJ
        return float(AJ._used_pair_hours())
    except Exception:
        return None


def gpu_free():
    rc, so, se = sh(['nvidia-smi', '--query-gpu=uuid,memory.free',
                     '--format=csv,noheader,nounits'], timeout=60)
    m = {}
    if rc == 0:
        for line in so.splitlines():
            parts = [x.strip() for x in line.split(',')]
            if len(parts) >= 2:
                try:
                    m[parts[0]] = int(parts[1])
                except ValueError:
                    pass
    return m.get(PROP_UUID), m.get(SIDE_UUID)


def svc_scope():
    rc, so, se = sh(['systemctl', '--user', 'list-units', '--all', '--plain',
                     '--no-legend', 'pbc-a4-start_services-*.scope'], timeout=30)
    active = []
    if rc == 0:
        for line in so.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[2] == 'active':
                active.append(parts[0])
    return (active[0] if active else 'none'), len(active)


def services_alive():
    rc1, so1, se1 = sh(['pgrep', '-u', 'dwong', '-x', 'llama-server'], timeout=30)
    rc2, so2, se2 = sh(['pgrep', '-u', 'dwong', '-f',
                        r'^/home/dwong/anaconda3/bin/python3 -B -c .*d3c_sidecar'], timeout=30)
    if rc1 not in (0, 1) or rc2 not in (0, 1):
        return None, None, None
    n1 = len([line for line in so1.splitlines() if line.strip()])
    n2 = len([line for line in so2.splitlines() if line.strip()])
    return n1 + n2, n1, n2


last_complete = None
last_change = time.time()
for i in range(1, 2001):
    complete, stops, retried, seen = complete_and_status()
    pc_pass, pc_nonpass = pair_checks()
    vp, last_verified = verified_pairs()
    ph = pair_hours()
    scope, scope_n = svc_scope()
    alive, prop_n, side_n = services_alive()
    pf, se = gpu_free()
    rc_file = LOG / 'continuation.rc'
    rc_txt = rc_file.read_text().strip() if rc_file.is_file() else None
    if complete != last_complete:
        last_complete = complete
        last_change = time.time()
    rec = {'ts': now(), 'iteration': i, 'return_code': rc_txt,
           'complete_attempts': complete, 'attempt_dirs': seen,
           'retried_arms': retried, 'stopped_terminals': stops,
           'pair_checks_pass': pc_pass, 'pair_checks_nonpass': pc_nonpass,
           'verified_pairs': vp, 'last_verified_campaign': last_verified,
           'pair_hours_used': ph, 'service_scope': scope,
           'service_scopes_active': scope_n, 'services_alive': alive,
           'proposer_procs': prop_n, 'sidecar_procs': side_n,
           'proposer_free_mib': pf, 'sidecar_free_mib': se}
    wake = None
    if rc_txt is not None:
        wake = 'continuation_end' if rc_txt == '0' else 'continuation_stop'
    elif stops > 0:
        wake = 'terminal_stop'
    elif scope_n != 1 or alive is None or alive < 2:
        wake = 'lost_service'
    elif pc_pass - (vp if vp is not None else -999) > 2:
        wake = 'relay_behind'
    elif time.time() - last_change >= 2700:
        wake = 'no_new_terminal_45m'
    if wake:
        rec['wake'] = wake
    print(json.dumps(rec, sort_keys=True), flush=True)
    if wake:
        break
    time.sleep(600)
