import json, sys, numpy as np
R = sys.argv[1]
a = json.load(open(R + '/d3a_g7_20261201/r1_d3_outcome_v2.json')); b = json.load(open(R + '/d3b_final_20261210/r1_d3_outcome_v2.json'))
sig = a['sigma_node']; rows = {(r['arm'], r['node'], r['instance_seed']): r for d in (a, b) for r in d['rows']}
nodes = sorted(sig)
for pair in (('A5','A2'), ('A2','A0'), ('A5','LADDER')):
    print(pair)
    for n in nodes + ['ALL']:
        ns = nodes if n == 'ALL' else [n]
        out = []
        for w in ('5','10','15','20'):
            d = []; miss = 0
            for t in ns:
                for s in sorted({k[2] for k in rows if k[1]==t}):
                    x, y = rows[(pair[0],t,s)]['y_raw_w'][w], rows[(pair[1],t,s)]['y_raw_w'][w]
                    if x is None or y is None: miss += 1; continue
                    d.append((x-y)/sig[t])
            out.append(f"w{w}: {np.mean(d):+.3f} (n={len(d)}, miss={miss})")
        fin = np.mean([(rows[(pair[0],t,s)]['y_raw']-rows[(pair[1],t,s)]['y_raw'])/sig[t] for t in ns for s in {k[2] for k in rows if k[1]==t}])
        print(f"  {n:24s}", ' '.join(out), f"final {fin:+.3f}")
