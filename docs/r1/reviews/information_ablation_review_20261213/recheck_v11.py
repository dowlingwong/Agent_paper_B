import json, sys, math, numpy as np
R = sys.argv[1]
a = json.load(open(R + '/d3a_g7_20261201/r1_d3_outcome_v2.json')); b = json.load(open(R + '/d3b_final_20261210/r1_d3_outcome_v2.json'))
sig = a['sigma_node']; rows = {(r['arm'], r['node'], r['instance_seed']): r for d in (a, b) for r in d['rows']}
nodes = sorted(sig)
print('arm node rule value dupP dupE calls runs calls/run unused cap')
for n in nodes + ['ALL']:
    for arm in ('A0','A2','A5','LADDER'):
        rs = [r for k, r in rows.items() if k[0]==arm and (n=='ALL' or k[1]==n)]
        s = lambda f: sum(r[f] for r in rs)
        print(n[:10], arm, s('rule_skips'), s('value_skips'), s('duplicates_proposed'), s('duplicates_executed'), s('llm_calls'), s('worker_runs'),
              round(np.mean([r['llm_calls']/r['worker_runs'] for r in rs]),3), sum(20-r['worker_runs'] for r in rs), sum(r['ended_on']=='llm_call_cap' for r in rs))
# t quantile by bisection on numerically integrated t CDF
def tcdf(x, df):
    xs = np.linspace(0, x, 200001); c = math.lgamma((df+1)/2)-math.lgamma(df/2)-0.5*math.log(df*math.pi)
    pdf = np.exp(c - (df+1)/2*np.log1p(xs**2/df)); return 0.5 + np.trapezoid(pdf, xs)
def tq(df):
    lo, hi = 1.0, 5.0
    for _ in range(60):
        m = (lo+hi)/2; lo, hi = (m, hi) if tcdf(m, df) < .975 else (lo, m)
    return (lo+hi)/2
D = np.array([[(rows[('A5',t,s)]['y_raw']-rows[('LADDER',t,s)]['y_raw'])/sig[t] for s in sorted({k[2] for k in rows if k[1]==t})] for t in nodes])
q17, q119 = tq(17), tq(119)
for t, n in enumerate(nodes):
    m = D[t].mean(); h = q17*D[t].std(ddof=1)/math.sqrt(18); print(n, f"{m:+.3f} [{m-h:+.3f}, {m+h:+.3f}]")
se = math.sqrt(sum(D[t].var(ddof=1)/18 for t in range(7)))/7; m = D.mean()
print('pooled t119', f"{m:+.3f} [{m-q119*se:+.3f}, {m+q119*se:+.3f}]")
