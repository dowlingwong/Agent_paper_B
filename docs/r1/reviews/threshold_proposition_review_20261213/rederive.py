"""Independent re-derivation of prop:app-gap and the weighted decomposition (reviewer check).

Does not import r1.c3.rules or the writer's validate.py. Symbolic steps use SymPy;
numeric steps use mpmath at 40 digits with a payoff integral over the increment
(Delta), which does not pass through the posterior mean or V(t).
Run: python -I rederive.py   (SymPy 1.11, mpmath; no data, no network)
"""
import random

import mpmath as mp
import sympy as sp

mp.mp.dps = 40
out = []


def say(*a):
    print(*a)


# ---------------------------------------------------------------- 1. symbolic
t, u, c, mu = sp.symbols("t u c mu", real=True)
tau, sig, p = sp.symbols("tau sigma p", positive=True)
s = sp.sqrt(tau**2 + sig**2)
z = (t - mu) / s
Phi = lambda x: (1 + sp.erf(x / sp.sqrt(2))) / 2  # noqa: E731
phi = lambda x: sp.exp(-x**2 / 2) / sp.sqrt(2 * sp.pi)  # noqa: E731
V = mu * Phi(-z) + tau**2 / s * phi(z)               # manuscript theory.tex definition
f = lambda x: phi((x - mu) / s) / s                  # N(mu, s^2) density  # noqa: E731
m = lambda x: mu + tau**2 / s**2 * (x - mu)          # E[Delta | H = x]  # noqa: E731
tstar = -mu * sig**2 / tau**2
say("1a  V'(t) + f(t) m(t) =", sp.simplify(sp.diff(V, t) + f(t) * m(t)))
say("1b  m(t*) =", sp.simplify(m(tstar)), "; m(h) - (tau^2/s^2)(h - t*) =",
    sp.simplify(m(u) - tau**2 / s**2 * (u - tstar)))
# Gap identity: G(c) = [V(t*) - V(c)] - (tau^2/s^2) * int_c^{t*} f(u)(t* - u) du vanishes at c = t*
# and has zero derivative in c (fundamental theorem of calculus), so it is identically zero.
dG = -sp.diff(V, t).subs(t, c) + tau**2 / s**2 * f(c) * (tstar - c)
say("1c  dG/dc =", sp.simplify(dG), "; G(t*) = 0 trivially (empty interval)")
d = sp.symbols("d", positive=True)
say("1d  int over [t*, t*+d] of |t*-u| du =", sp.simplify(sp.integrate(u - tstar, (u, tstar, tstar + d))),
    "; max f =", sp.simplify(f(mu)))
# sigma = 0: t* = 0, s = tau, identity still holds (no division by sigma anywhere)
say("1e  sigma=0: t* =", tstar.subs(sig, 0), "; dG/dc at sigma=0 =", sp.simplify(dG.subs(sig, 0)))

# Weighted decomposition, K = 3 generic types with probabilities q and weights w
q = sp.symbols("q1:4", positive=True)
w = sp.symbols("w1:4", positive=True)
tt = sp.symbols("t1:4", real=True)
W = sum(qi * wi for qi, wi in zip(q, w))
b = sum(qi * wi * ti for qi, wi, ti in zip(q, w, tt)) / W
var = sum(qi * wi * (ti - b)**2 for qi, wi, ti in zip(q, w, tt)) / W
direct = sum(qi * wi * (ti - c)**2 for qi, wi, ti in zip(q, w, tt))
say("1f  E[w(t-c)^2] - E[w]{Var_w(t)+(E_w t - c)^2} =", sp.simplify(direct - W * (var + (b - c)**2)))
say("1g  argmin_c of the mean bound =", sp.solve(sp.diff(direct, c), c)[0].equals(b))
say("1h  zero weights: direct =", direct.subs({wi: 0 for wi in w}))

# ------------------------------------------------- 2. exact numeric, independent route
SQ2PI = mp.sqrt(2 * mp.pi)


def loss_direct(muv, tv, sv, pv, cv):
    """(1-p) E[Delta (1{H>t*} - 1{H>c})], integrating over Delta with eta analytic."""
    mu_, tau_, sg = map(mp.mpf, (muv, tv, sv))
    ts = -mu_ * sg**2 / tau_**2
    dens = lambda x: mp.npdf(x, mu_, tau_)  # noqa: E731
    if sg == 0:
        lo, hi = sorted((ts, mp.mpf(cv)))
        sign = 1 if ts < cv else -1
        val = sign * mp.quad(lambda x: x * dens(x), [lo, hi])
    else:
        g = lambda x: x * dens(x) * (mp.ncdf((x - ts) / sg) - mp.ncdf((x - cv) / sg))  # noqa: E731
        pts = sorted({mu_ - 12 * tau_, mu_ + 12 * tau_, ts, mp.mpf(cv), mu_})
        val = mp.quad(g, [-mp.inf] + pts + [mp.inf])
    return (1 - pv) * val, ts


def bound(muv, tv, sv, pv, cv):
    s_ = mp.sqrt(mp.mpf(tv)**2 + mp.mpf(sv)**2)
    ts = -mp.mpf(muv) * mp.mpf(sv)**2 / mp.mpf(tv)**2
    return (1 - pv) * mp.mpf(tv)**2 * (ts - cv)**2 / (2 * SQ2PI * s_**3)


def gap_formula(muv, tv, sv, pv, cv):
    """Manuscript middle expression via mp.quad of f(u)(t*-u)."""
    s_ = mp.sqrt(mp.mpf(tv)**2 + mp.mpf(sv)**2)
    ts = -mp.mpf(muv) * mp.mpf(sv)**2 / mp.mpf(tv)**2
    val = mp.quad(lambda x: mp.npdf(x, muv, s_) * (ts - x), [cv, ts])
    return (1 - pv) * mp.mpf(tv)**2 / s_**2 * abs(val)


rng = random.Random(20261213)
cases = [(1, 1, 1, 0, 1), (0, 1, 1, 0, 12), (0, 1, 1, 0, -12), (1, 1, 0, 0.25, 1),
         (-1e-8, 1e-4, 1, 0.25, 0), (0.3, 0.15, 1, 0, 0), (-0.3, 0.15, 1, 0, 0)]
for _ in range(200):
    cases.append((rng.uniform(-3, 3), 10**rng.uniform(-1.5, 0.7), rng.choice([0, 10**rng.uniform(-1.5, 0.7)]),
                  rng.choice([0, rng.uniform(0, 0.95)]), rng.uniform(-6, 6)))
worst_id, worst_ratio, min_slack, viol = mp.mpf(0), mp.mpf("inf"), mp.mpf("inf"), 0
for k, (muv, tv, sv, pv, cv) in enumerate(cases):
    L, ts = loss_direct(muv, tv, sv, pv, cv)
    G = gap_formula(muv, tv, sv, pv, cv)
    U = bound(muv, tv, sv, pv, cv)
    rel = abs(L - G) / max(abs(L), mp.mpf("1e-30"))
    if rel > worst_id:
        worst_id, worst_case = rel, (muv, tv, sv, pv, cv, L, G)
    if L < -mp.mpf("1e-30") or L > U * (1 + mp.mpf("1e-25")):
        viol += 1
    if L > 0:
        worst_ratio = min(worst_ratio, U / L)
    if k < 7:
        say(f"2.{k}  mu={muv} tau={tv} sigma={sv} p={pv} c={cv}: t*={mp.nstr(ts, 8)} "
            f"L={mp.nstr(L, 10)} U={mp.nstr(U, 10)} U/L={mp.nstr(U / L, 6) if L else 'n/a'}")
say("2.worst", [mp.nstr(x, 8) for x in worst_case])
say(f"2.all {len(cases)} cases: max rel |L_direct - manuscript integral| = {mp.nstr(worst_id, 3)};"
    f" violations of 0<=L<=U: {viol}; min U/L = {mp.nstr(worst_ratio, 8)}")
# Oracle and zero-weight: c = t* gives 0; p = 1 gives 0
say("2.z  c=t*:", loss_direct(0.7, 0.5, 1.3, 0.2, -0.7 * 1.69 / 0.25)[0], " p=1:", loss_direct(1, 1, 1, 1, 1)[0])
# Small-tau limit with mu != 0: bound ~ mu^2 sigma^4/(tau^2 s^3) diverges, loss stays below |mu|
for tv in (0.15, 0.05, 0.01):
    L, _ = loss_direct(0.3, tv, 1, 0, 0)
    say(f"2.t  mu=0.3 sigma=1 c=0 tau={tv}: L={mp.nstr(L, 6)} U={mp.nstr(bound(0.3, tv, 1, 0, 0), 6)}")

# ------------------------------------- 3. bound-optimal constant vs loss-optimal constant
types = [(-0.5, 1.0, 1.0, 0.0), (2.0, 0.6, 1.0, 0.0)]  # (mu, tau, sigma, p), equal probability
mean_L = lambda cv: sum(loss_direct(a, b_, c_, d_, cv)[0] for a, b_, c_, d_ in types) / 2  # noqa: E731
ws = [(1 - d_) * b_**2 / (2 * SQ2PI * mp.sqrt(b_**2 + c_**2)**3) for a, b_, c_, d_ in types]
ts_ = [-a * c_**2 / b_**2 for a, b_, c_, d_ in types]
cb = sum(x * y for x, y in zip(ws, ts_)) / sum(ws)
dmean = lambda cv: sum((1 - d_) * mp.npdf(cv, a, mp.sqrt(b_**2 + c_**2)) * (a + b_**2 / (b_**2 + c_**2) * (cv - a))
                       for a, b_, c_, d_ in types)  # d/dc mean L = mean f(c) m(c)  # noqa: E731
grid = [cb - 4 + k / 10 for k in range(81)]
lo_ = next(g_ for g_, h_ in zip(grid, grid[1:]) if dmean(g_) * dmean(h_) <= 0)
cl = mp.findroot(dmean, (lo_, lo_ + 0.1), solver="illinois", tol=1e-25)
say(f"3   two types: weighted centre (bound minimiser) c={mp.nstr(cb, 6)}, mean loss {mp.nstr(mean_L(cb), 6)};"
    f" loss minimiser c={mp.nstr(cl, 6)}, mean loss {mp.nstr(mean_L(cl), 6)}")

# ------------------------------- 4. smoothing can raise the estimated bound (manuscript claim)
sg, cv = 1.0, 5.0
A = [(0.5, 1.0), (-0.05, 0.1)]  # (mu, tau), equal probability; sharp forecast
def mean_bound(pairs):
    return sum(bound(m_, t_, sg, 0, cv) for m_, t_ in pairs) / len(pairs)
mbar = sum(m_ for m_, _ in A) / 2
tbar2 = sum(t_**2 for _, t_ in A) / 2 + sum((m_ - mbar)**2 for m_, _ in A) / 2
smooth = [(mbar, mp.sqrt(tbar2))] * 2
say(f"4   sharp t*={[mp.nstr(-m_ * sg**2 / t_**2, 4) for m_, t_ in A]} mean bound {mp.nstr(mean_bound(A), 6)};"
    f" pooled (fully smoothed) t*={mp.nstr(-mbar / tbar2, 4)} mean bound {mp.nstr(mean_bound(smooth), 6)}; c={cv}")
