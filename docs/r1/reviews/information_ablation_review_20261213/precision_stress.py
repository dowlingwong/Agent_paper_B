# Reviewer stress test of the §4 precision display. Mac Python, NumPy only.
import numpy as np
rng = np.random.Generator(np.random.PCG64(2026121399))
T14 = 2.1447866879169273  # t_{0.975, 14}
def study(x):
    """x: (n, tasks, 3) start-level paired means. Returns est, boot lo/hi, stratified-t lo/hi."""
    n, tasks, _ = x.shape
    est = x.mean(axis=(1, 2))
    z = np.zeros((n, 999))
    for t in range(tasks):
        ix = rng.integers(3, size=(n, 999, 3))
        z += x[np.arange(n)[:, None, None], t, ix].mean(axis=2) / tasks
    lo, hi = np.quantile(z, [.025, .975], axis=1, method="linear")
    s2 = x.var(axis=2, ddof=1).mean(axis=1)            # pooled within-task variance
    se = np.sqrt(s2 / 3 / tasks)
    df = tasks * 2
    from math import inf
    tq = {14: T14, 6: 2.4469118511449692}[df]
    return est, lo, hi, est - tq * se, est + tq * se
def report(name, gen, reps=10000):
    out = []
    for _ in range(reps // 100):
        out.append(np.column_stack(study(gen(100))))
    a = np.vstack(out)
    est, lo, hi, tlo, thi = a.T
    print(f"{name:28s} sd_mean={est.std(ddof=1):.4f} boot_hw={np.median((hi-lo)/2):.4f} "
          f"boot_cov={np.mean((lo<=0)&(hi>=0)):.4f} boot_pos={np.mean(lo>0):.4f} boot_+0.03={np.mean(lo+.03>0):.4f} | "
          f"t_hw={np.median((thi-tlo)/2):.4f} t_cov={np.mean((tlo<=0)&(thi>=0)):.4f} t_pos={np.mean(tlo>0):.4f} t_+0.03={np.mean(tlo+.03>0):.4f}")
# 1. writer's anchor, for reference
report("anchor sd .09", lambda n: rng.normal(0, .09, (n, 7, 3)))
# 2. sparse matching: same row-level noise, ~4 matched rows per start instead of ~8.6
for rows_per_start in (4, 3):
    sd = .09 * np.sqrt((181/21) / rows_per_start)
    report(f"anchor rescaled {rows_per_start} rows/start", lambda n, sd=sd: rng.normal(0, sd, (n, 7, 3)))
# 3. tail rescaled: one -7.79 loss in a start of 4 matched rows => -1.95 start mean
def tail(n, loss):
    x = rng.normal(0, .09, (n, 7, 3))
    return x - loss * ((rng.random(x.shape) < 1/21) - 1/21)
report("tail 0.60 (writer)", lambda n: tail(n, .60))
report("tail 1.95 (4 rows/start)", lambda n: tail(n, 7.79/4))
# 4. empirical plug-in from released per-task Kev-vs-T start-bootstrap extremes (kev_decision_value REPORT)
#    lo/hi of a 3-start percentile bootstrap equal the min/max start means; mid recovers the task mean (clipped).
tasks = {  # est, lo, hi (net utility, Kev - T)
 "digits": (0.010526, 0.0, 0.025), "breast_w": (0, 0, 0), "climate": (-0.237637, -0.506534, 0.02),
 "credit": (-0.000178, -0.002276, 0.001178), "ionosphere": (-0.002958, -0.040184, 0.011111),
 "sonar": (-0.004696, -0.013586, 0.004025), "tabular": (0.021217, 0.016383, 0.026379)}
E = []
for est, lo, hi in tasks.values():
    mid = min(max(3 * est - lo - hi, lo), hi)
    v = np.array([lo, mid, hi]); E.append(v - v.mean())
E = np.array(E)
print("empirical centred start values per task (sd):", np.round(E.std(axis=1, ddof=1), 4),
      "implied start sd (rms):", round(float(np.sqrt((E.var(axis=1, ddof=1)).mean())), 4))
report("empirical plug-in", lambda n: E[np.arange(7)[None, :, None], rng.integers(3, size=(n, 7, 3))])
