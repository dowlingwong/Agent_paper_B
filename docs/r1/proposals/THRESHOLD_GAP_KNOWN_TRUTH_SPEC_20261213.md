# Threshold-gap known-truth validation — frozen spec

**Task.** `local/20261213-04`, runbook §4C items 1–2.  
**Manuscript pin.** `paper_B_manuscript` `31a0483b0d455125d9d62ebbebf0e57942f878bd`.  
**Status.** Frozen before numerical execution; CPU-only synthetic checks. No real label, evaluation, gate or C1 material.

## 1. Quantity under test

For inert mass $\pi$, non-inert $\Delta\sim\mathcal N(\mu,\tau^2)$ with $\tau>0$, independent
$\eta\sim\mathcal N(0,\sigma^2)$, $H=\Delta+\eta$, $s^2=\tau^2+\sigma^2$, and oracle threshold
$t^*=-\mu\sigma^2/\tau^2$, define

\[
V(t)=\mu\Phi((\mu-t)/s)+\frac{\tau^2}{s}\phi((t-\mu)/s),
\quad
L(c)=(1-\pi)\{V(t^*)-V(c)\},
\quad
B(c)=(1-\pi)\frac{\tau^2(t^*-c)^2}{2\sqrt{2\pi}s^3}.
\]

The implementation must reproduce $L(c)$ independently by quadrature of the posterior mean between $c$ and
$t^*$, and by paired Monte Carlo payoff differences. It must verify $L(c)\ge0$, $L(c)\le B(c)$ and
$L(t^*)=0$ within the tolerances below.

## 2. Frozen cases

All thresholds are fixed before sampling. The base case is $(\mu,\tau,\sigma,\pi,c)=(-1,1,1,0,0)$.

| Case | Variation |
|---|---|
| identical | $\mu=0$, $c=t^*=0$ |
| miscentering | base case, $c=0$ while $t^*=-1$ |
| tiny-variance | $\mu=0,\tau=10^{-6},\sigma=1,c=10^{-6}$ |
| tail | $\mu=-3,\tau=1,\sigma=1,c=-6$ |
| inert | base case with $\pi=0.5$ |
| low-noise | base case with $\sigma=0.1$ |
| high-noise | base case with $\sigma=3$ |
| narrow-signal | base case with $\tau=0.1$ |
| wide-signal | base case with $\tau=3$ |
| zero-noise | $\mu=-1,\tau=1,\sigma=0,c=0$ |

A population decomposition check uses five opportunities with different $(\mu,\tau,\sigma,\pi)$ and one fixed
$c$. It verifies

\[
\sum_i w_i(t_i-c)^2=\sum_i w_i\{\mathrm{Var}_w(t)+(E_w[t]-c)^2\}
\]

and the all-zero-weight limit separately.

## 3. Frozen tolerances and Monte Carlo criteria

- Closed form versus adaptive quadrature: absolute error $\le10^{-12}$ and relative error $\le10^{-10}$.
- Nonnegativity and bound: violation $\le10^{-12}$ is a failure; no unexplained violation is allowed.
- Oracle loss: absolute value $\le10^{-12}$.
- Monte Carlo: 1,000,000 paired draws per case, seed `20261213`, common random numbers for oracle and static
  actions. The paired loss estimate must lie within four Monte Carlo standard errors of the quadrature loss.
  The Monte Carlo bound check uses the same four-standard-error tolerance only when the estimated number of
  paired disagreements is at least 100; otherwise the case is reported as MC-underpowered and quadrature remains
  the exact check.
- Population decomposition: absolute and relative errors $\le10^{-12}$.
- No tolerance may be changed after seeing results. Any failed check is retained and reported.

## 4. Required diagnostics

For every case report parameters, $t^*$, closed-form loss, quadrature loss, bound, MC loss, MC standard error,
paired disagreement count and pass/fail for each criterion. Report tail looseness $B-L$ and the ratio $B/L$
when $L>0$. The all-zero-weight case must report zero without constructing a weighted mean.

## 5. Labeled misspecification stress

Run one discrete two-point increment model ($\Delta\in\{-1,+1\}$ with equal probability, $\sigma=0$) and one
heavy-tailed Student-t noise model with 3 degrees of freedom. These are outside the Gaussian proposition.
Report whether the Gaussian closed form or bound fails; do not relabel a failure as a proposition violation.
The stress tests demonstrate assumption sensitivity only.
