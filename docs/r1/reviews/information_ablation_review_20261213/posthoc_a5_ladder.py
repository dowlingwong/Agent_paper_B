import json, sys, collections
import numpy as np
R = sys.argv[1]
a = json.load(open(R + '/d3a_g7_20261201/r1_d3_outcome_v2.json'))
b = json.load(open(R + '/d3b_final_20261210/r1_d3_outcome_v2.json'))
print('sigma equal', a['sigma_node'] == b['sigma_node'], a['sigma_node'])
print('predecl', a['predeclaration_sha256'] == b['predeclaration_sha256'], 'noise', a['noise_source_sha256'] == b['noise_source_sha256'])
sig = a['sigma_node']
rows = {}
for d in (a, b):
    for r in d['rows']:
        k = (r['arm'], r['node'], r['instance_seed'], r['repetition'])
        assert k not in rows
        rows[k] = r
nodes = sorted({k[1] for k in rows})
print(nodes)
# checks
bad = 0
pairs = collections.defaultdict(list)
for k, r in rows.items():
    if r['arm'] != 'A5': continue
    l = rows.get(('LADDER',) + k[1:])
    assert l is not None
    for f in ('instance_id', 'start_config_hash', 'memory_mode', 'audit_seeds', 'status', 'repetition'):
        if r[f] != l[f]:
            bad += 1; print('mismatch', k, f, r[f], l[f])
    assert r['status'] == 'complete'
    pairs[k[1]].append((k[2], (r['y_raw'] - l['y_raw']) / sig[k[1]], r['y_raw'] - l['y_raw']))
print('mismatches', bad)
for n in nodes: pairs[n].sort()
print({n: len(pairs[n]) for n in nodes})
D = np.array([[p[1] for p in pairs[n]] for n in nodes])  # 7 x 18
Draw = np.array([[p[2] for p in pairs[n]] for n in nodes])
# cross-check arm means against released
for arm in ('A0', 'A2', 'A5', 'LADDER', 'A3'):
    v = [rows[k]['y_raw'] / sig[k[1]] for k in rows if k[0] == arm]
    print(arm, len(v), np.mean(v))
rng = np.random.Generator(np.random.PCG64(2026121313))
B = 20000
means = np.zeros((B, 7))
for t in range(7):
    ix = rng.integers(18, size=(B, 18))
    means[:, t] = D[t][ix].mean(axis=1)
pooled = means.mean(axis=1)
print('task  raw_mean  std_mean  lo  hi  sd  n_pos n_neg n_zero')
for t, n in enumerate(nodes):
    lo, hi = np.quantile(means[:, t], [.025, .975], method='linear')
    print(f"{n:24s} {Draw[t].mean():+.4f} {D[t].mean():+.4f} [{lo:+.4f}, {hi:+.4f}] sd={D[t].std(ddof=1):.4f} pos={int((D[t]>0).sum())} neg={int((D[t]<0).sum())} zero={int((D[t]==0).sum())}")
lo, hi = np.quantile(pooled, [.025, .975], method='linear')
print(f"pooled equal-task {D.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]  (126 mean {D.ravel().mean():+.4f})")
# order sensitivity: alternative bootstrap of the order of tasks consumption does not change dist; t interval as cross-check
from math import sqrt
x = D.ravel(); se = x.std(ddof=1)/sqrt(len(x))
print('naive t-ish', x.mean(), x.mean()-1.98*se, x.mean()+1.98*se)
# budget accounting
print('\narm node campaigns ended_on counts | mean calls runs | worker_runs<20')
for arm in ('A0', 'A2', 'A5', 'LADDER'):
    tot = collections.Counter()
    for n in nodes:
        rs = [rows[k] for k in rows if k[0] == arm and k[1] == n]
        c = collections.Counter(r['ended_on'] for r in rs); tot += c
        print(arm, n, dict(c), round(np.mean([r['llm_calls'] for r in rs]),1), round(np.mean([r['worker_runs'] for r in rs]),2), sum(r['worker_runs'] < 20 for r in rs), 'unused_runs', sum(20 - r['worker_runs'] for r in rs))
    print(arm, 'TOTAL', dict(tot))
