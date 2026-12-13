import json, sys, numpy as np
R = sys.argv[1]
a = json.load(open(R + '/d3a_g7_20261201/r1_d3_outcome_v2.json'))
b = json.load(open(R + '/d3b_final_20261210/r1_d3_outcome_v2.json'))
sig = a['sigma_node']
rows = {(r['arm'], r['node'], r['instance_seed']): r for d in (a, b) for r in d['rows']}
print('y_raw_w example', rows[('A2','tabular_mlp',sorted(k[2] for k in rows if k[1]=='tabular_mlp')[0])]['y_raw_w'])
n='tabular_mlp'
seeds = sorted({k[2] for k in rows if k[1]==n})
def y(arm,s): return rows[(arm,n,s)]['y_raw']/sig[n]
cap = [s for s in seeds if rows[('A2',n,s)]['ended_on']=='llm_call_cap']
print('A2 cap seeds', cap, 'A5 cap', [s for s in seeds if rows[('A5',n,s)]['ended_on']=='llm_call_cap'])
for c,(x,z) in {'A5-A2':('A5','A2'),'A2-A0':('A2','A0'),'LADDER-A2':('LADDER','A2'),'A5-A0':('A5','A0')}.items():
    d = np.array([y(x,s)-y(z,s) for s in seeds]); dc = np.array([y(x,s)-y(z,s) for s in cap]); dn=np.array([y(x,s)-y(z,s) for s in seeds if s not in cap])
    print(c, 'mean', round(d.mean(),3), 'cap-start sum/18', round(dc.sum()/18,3), 'noncap mean', round(dn.mean(),3), 'cap mean', round(dc.mean(),3))
for s in cap:
    r=rows[('A2',n,s)]; print(s, 'A2 runs',r['worker_runs'],'calls',r['llm_calls'],'rule_skips',r['rule_skips'],'value_skips',r['value_skips'], 'A2-A0', round(y('A2',s)-y('A0',s),3), 'A5-A2', round(y('A5',s)-y('A2',s),3), 'y_w', r['y_raw_w'])
# random-order variant of the post-hoc bootstrap (draw-major)
nodes = sorted(sig)
D = np.array([[ (rows[('A5',t,s)]['y_raw']-rows[('LADDER',t,s)]['y_raw'])/sig[t] for s in sorted({k[2] for k in rows if k[1]==t})] for t in nodes])
rng = np.random.Generator(np.random.PCG64(2026121313))
ix = rng.integers(18, size=(20000, 7, 18))
m = np.take_along_axis(np.broadcast_to(D, (20000,7,18)), ix, axis=2).mean(axis=2)
print('draw-major pooled', np.quantile(m.mean(1), [.025,.975]), 'ionosphere', np.quantile(m[:,4],[.025,.975]))
