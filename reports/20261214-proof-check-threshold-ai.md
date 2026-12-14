# Independent proof check (R1-PROOF-POLICY): threshold value, per-proposal threshold gap, dispersion/offset bound

Reviewer: independent AI proof check (Claude), 14 Dec 2026. I had not seen this proof before.
Source: manuscript repo `~/.paperb-coordinator/ms13`, `origin/main` = `9c36565230c60fc3b762141dd3ff38f557d86961`. Read with `git show`; no repository was modified.
Files read: `sections/appendix.tex` (lines 1-90, 185-250), `sections/theory.tex` (lines 1-40), `sections/app_theory_main.tex` (lines 1-30), `figures/threshold.tex`.
Diff since the earlier review commit `cbe40fb2` (appendix.tex): only the clause "with $t=0$ by convention" was removed from the Dispersion-and-offset paragraph (plus an unrelated table caption).

**Verdict: CORRECT WITH MINOR FIXES.** No mathematical error found. The constant in `w` is right, the identity is exact (no approximation is claimed or used), and the bound holds for the full stated parameter range. The minor fixes concern stated hypotheses and conventions, plus one status inconsistency.

---

## 1. Statements under review and premises

### Premises from `sections/theory.tex` (lines ~6-24)
- P1. $s^2=\tau^2+\sigma^2$, $z=(t-\mu)/s$, $V(t;\mu,\tau,\sigma)=\mu\Phi(-z)+(\tau^2/s)\phi(z)$, defined as $\mathbb E[\Delta\,\mathbf 1\{\Delta+\eta>t\}]$ for $\Delta\sim N(\mu,\tau^2)$ and $\eta\sim N(0,\sigma^2)$ independent, with $\tau>0$ and $\sigma\ge0$.
- P2. Prop. `onestep`: $m_n=\mathbb E[\Delta_n\mid\mathcal O_n\vee\sigma(H_n)]$, $V^*_n=\mathbb E[m_n^+\mid\mathcal O_n]$, and (i) every admissible keep rule has $\mathbb E[\Delta_nk_n\mid\mathcal O_n]\le a_nV^*_n$, with equality for $k_n=a_n\mathbf 1\{m_n>0\}$.
- P3. Closed form: given $\mathcal O_n$, the edit is a no-op with probability $\pi_n<1$ (and then $H_n=0$, $\Delta_n=0$). Otherwise $\Delta_n\sim N(\mu_n,\tau_n^2)$ with $\tau_n>0$, and $H_n=\Delta_n+\eta_n$ with $\eta_n\sim N(0,\sigma_n^2)$ independent. Then $\{H_n=0\}$ identifies the no-op a.s., the Bayes keep rule on $\{H_n\ne0\}$ is $H_n>t^*_n=-\mu_n\sigma_n^2/\tau_n^2$, and $V^*_n=(1-\pi_n)V(t^*_n;\mu_n,\tau_n,\sigma_n)$.

### Prop. `app-threshold` (appendix l.16-18) and edge-case remark (l.20)
Let $\Delta\sim N(\mu,\tau^2)$ and $H=\Delta+\eta$ with $\eta\sim N(0,\sigma_d^2)$ independent. If $\tau>0$ and $\sigma_d>0$, then the rule "keep iff $H>t$" has value $V(t)$, its unique maximiser is $t^*=-\mu\sigma_d^2/\tau^2$, and $t=0$ is optimal iff $\mu=0$. Edge cases: if $\sigma_d=0$, then $t=0$ is the unique finite optimum. If $\tau=0$, $t^*$ is undefined, and the decision is determined by the sign of $\mu$, with all rules tied at $\mu=0$.

### Prop. `app-gap` (appendix l.58-65), proof at l.239-245
Assume the closed form P3 with $\tau_n>0$, $\sigma_n\ge0$ and $\pi_n<1$. Let $\tilde t$ be finite and $\mathcal O_n$-measurable, and assume a kept no-op pays zero. Let $f_n$ be the $N(\mu_n,s_n^2)$ density. Then
$$V^*_n-(1-\pi_n)V(\tilde t)=(1-\pi_n)\frac{\tau_n^2}{s_n^2}\Big|\int_{\tilde t}^{t^*_n}f_n(u)(t^*_n-u)\,du\Big|\le(1-\pi_n)\frac{\tau_n^2(t^*_n-\tilde t)^2}{2\sqrt{2\pi}\,s_n^3}.$$

### "Dispersion and offset (pending review)" (appendix l.67-85)
Take a population of execution opportunities and a finite constant $c$. Let $t=t^*_n$ and $w=(1-\pi_n)\tau_n^2/(2\sqrt{2\pi}s_n^3)$, with zero loss and zero weight where $\pi_n=1$. Then $\mathbb E[V^*_n-(1-\pi_n)V(c)]\le\mathbb E[w(t-c)^2]$, and both sides vanish if $\mathbb E[w]=0$. If $0<\mathbb E[w]<\infty$ and $\mathbb E[wt^2]<\infty$, then $\mathbb E[w(t-c)^2]=\mathbb E[w]\{\mathrm{Var}_w(t)+(\mathbb E_w t-c)^2\}$. The bound (not the loss) is minimised at $c=\mathbb E_w t$, and the same holds for a kind-dependent cutoff $c(X)$ after decomposing within kind.

---

## 2. Line-by-line check

### 2.1 Value formula $V$ (P1)
$m(h)=\mathbb E[\Delta\mid H=h]=\mu+(\tau^2/s^2)(h-\mu)$. Then $\mathbb E[\Delta\mathbf 1\{H>t\}]=\mathbb E[m(H)\mathbf 1\{H>t\}]=\mu\Phi(-z)+(\tau^2/s^2)\,s\,\phi(z)$, using $\mathbb E[(H-\mu)\mathbf 1\{H>t\}]=s\phi(z)$ (stated in the `onestep` proof, l.197). This is correct, and Monte Carlo agrees (check 1).

### 2.2 Proof of `app-threshold` (l.224-225)
- $V(t)=\int_t^\infty m(h)f(h)\,dh$, where $mf$ is continuous and integrable. By the FTC, $V'(t)=-f(t)m(t)$. **Correct.**
- $m(t)=(\tau^2/s^2)(t-t^*)$, since $\mu-\mu s^2/\tau^2=-\mu\sigma^2/\tau^2=t^*$. **Correct; the sign is right.**
- $f>0$ and $\tau>0$, so $V'>0$ on $(-\infty,t^*)$ and $V'<0$ on $(t^*,\infty)$. $t^*$ is therefore the unique maximiser over finite $t$. It also dominates $t=\pm\infty$ (values $\mu$ and $0$) because $V$ is strictly monotone on each side. **Correct.**
- "t=0 optimal iff μ=0": with $\sigma_d>0$, $t^*=0\iff\mu=0$. The proof leaves this one-line step implicit (optional fix O1).
- Edge cases (l.20): for $\sigma_d=0$, $t^*=0$ and the same derivative argument applies. For $\tau=0$, $\Delta\equiv\mu$, so $H$ carries no information about $\Delta$. Then always keep if $\mu>0$, always discard if $\mu<0$, and every rule ties at $\mu=0$. **Correct.** Note that "always keep" is $t=-\infty$, not a finite threshold, and the text correctly does not call it one.
- The hypothesis $\sigma_d>0$ is needed only for the "iff μ=0" clause. The maximiser statement also holds for $\sigma_d=0$, which the edge-case remark covers.

### 2.3 Proof of `app-gap` (l.239-245)
- Conditioning on $\mathcal O_n$ makes $\tilde t$ a constant. On a no-op, $H_n=0$ and $\Delta_n=0$, so both rules earn $0$ ("a kept no-op pays zero"). The threshold rule's value is therefore $(1-\pi_n)V(\tilde t)$, and $V^*_n=(1-\pi_n)V(t^*_n)$ by P3. **Correct.**
- $V'(u)=f_n(u)(\tau_n^2/s_n^2)(t^*_n-u)$, as in 2.2. For $\sigma_n=0$: $s_n=\tau_n$, $t^*_n=0$ and $V'(u)=-uf_n(u)$. This is consistent. **Correct.**
- $V(t^*)-V(\tilde t)=\int_{\tilde t}^{t^*}V'(u)\,du$. If $\tilde t<t^*$, the integrand is $\ge0$ and so is the integral. If $\tilde t>t^*$, both the integrand and the orientation flip, and the integral is again $\ge0$. The absolute value is therefore harmless: it equals the signed integral. **Correct.**
- Bound: $f_n\le1/(s_n\sqrt{2\pi})$ and $\int|t^*-u|\,du$ over the interval is $(t^*-\tilde t)^2/2$. The product is $(1-\pi_n)\frac{\tau_n^2}{s_n^2}\cdot\frac{1}{s_n\sqrt{2\pi}}\cdot\frac{(t^*-\tilde t)^2}{2}$, which equals the stated bound. **The constant $2\sqrt{2\pi}$ and the power $s_n^3$ are correct.**
- No Taylor or Gaussian approximation is used. The identity is exact and the bound is a global inequality valid for every finite $\tilde t$. Figure 2 calls them "exact expected loss" and "upper bound", which is accurate.

### 2.4 Dispersion and offset (l.67-85)
- Averaging: per opportunity, $0\le V^*_n-(1-\pi_n)V(c)\le w(t-c)^2$. The constant $c$ is trivially pre-execution measurable. Both sides are nonnegative, so their expectations exist in $[0,\infty]$ and the inequality survives averaging with no integrability assumption. **Correct.**
- $\mathbb E[w]=0$ implies $w=0$ a.s., hence $\pi_n=1$ a.s. (because $\tau_n>0$ and $s_n<\infty$), and both sides vanish. **Correct.**
- Decomposition: with $\mathbb E[w]<\infty$ and $\mathbb E[wt^2]<\infty$, Cauchy-Schwarz gives $\mathbb E[w|t|]<\infty$, so $\mathbb E_w t$ is finite. The cross term is $2(\mathbb E_wt-c)\,\mathbb E[w(t-\mathbb E_wt)]=0$. **Correct.** The hypothesis $\mathbb E[w]<\infty$ is genuinely needed, because $w\le(1-\pi)/(2\sqrt{2\pi}\,\tau)$ is unbounded as $\tau\to0$. It is stated.
- "Bound smallest at $c=\mathbb E_wt$, but the loss need not be": **correct.** The local ratio of loss to bound is $\exp(-\mu^2s^2/(2\tau^4))$ (§3), which varies across opportunities, so the loss-minimising constant differs from $\mathbb E_wt$ in general.
- Kind-dependent cutoff $c(X)$: valid if $X$ is pre-execution information, so that $c(X)$ is $\mathcal O_n$-measurable as `app-gap` requires. The within-kind decomposition needs $0<\mathbb E[w\mid X]<\infty$ and finite $\mathbb E[wt^2\mid X]$ for each kind (minor, M3).

### 2.5 Issues found (all minor; no error)

- **M1 (the "by convention" case, l.68).** After commit 9603d2b removed "with $t=0$ by convention", $t=t^*_n$ may be undefined on a certain no-op ($\pi_n=1$), because P3 does not define $(\mu_n,\tau_n)$ there. The expressions $w(t-c)^2$, $wt$ and $wt^2$ in $\mathbb E[w(t-c)^2]$, $\mathbb E_w[\cdot]$ and $\mathrm{Var}_w$ then contain $0\times$(undefined). "Assign zero loss and weight there" sets $w=0$ but does not by itself make $wt$ defined. "The product vanishes for a certain no-op" reads most naturally as applying to $(1-\pi_n)V(c)$ only. The value chosen for $t$ is irrelevant, since every term carries the factor $w=0$, so the convention was harmless but not redundant. **Fix:** either restore "and any finite $t$ there (say $t=0$)", or write "Assign zero loss and weight there, and set $w(t-c)^2$, $wt$ and $wt^2$ to zero."
- **M2 (population hypothesis $\tau_n>0$).** "With $\tau_n>0$, zero weight means $\pi_n=1$" presupposes that every opportunity has $\tau_n>0$. If the population contains $\tau_n=0$ opportunities (allowed by the edge-case remark at l.20), then $t^*_n$ is undefined, `app-gap` does not apply, and such an opportunity can have positive loss $|\mu_n|\cdot\mathbb P(\text{wrong side of }c)$ that the right-hand side does not cover. **Fix:** state "Suppose $\tau_n>0$ almost surely (the premise of Proposition app-gap)."
- **M3 (optional).** In the $c(X)$ sentence, say that $X$ is pre-execution information and that the within-kind moments are finite with positive within-kind weight.
- **M4 (status wording, l.6 vs l.8).** Line 6 lists Prop. `app-gap` among the statements "AI-checked with independent spot checks". Line 8 says its "current statement and proof ... and its extension across edits below still await an independent proof check". The l.67 heading and the Figure caption say "pending review". This is internally consistent only if l.6 is read as referring to an earlier version. Once this check is accepted, the coordinator should update l.8, the l.67 heading and the Figure caption together, and should not leave l.6 implying that the current text was already checked.
- **O1 (optional).** Add to the `app-threshold` proof: "Since $\sigma_d>0$, $t^*=0$ iff $\mu=0$."
- **O2 (optional remark, not an error).** The bound is first-order tight only at $\mu_n=0$: as $\tilde t\to t^*$, loss/bound $\to\exp(-\mu^2s^2/(2\tau^4))$. It is very loose when $\tau_n\to0$ with $\sigma_n$ fixed: $t^*\sim-\mu\sigma^2/\tau^2$, so the bound at $\tilde t=0$ grows like $\tau^{-2}$ while the loss stays bounded (check 7). The text already says the bound gives no lower bound on the gain. It may help to add that the bound can be loose by orders of magnitude when $|t^*_n-\mu_n|\gg s_n$.

### 2.6 Edge cases checked

| Case | Outcome |
|---|---|
| $\pi_n\to1$ | Loss and bound both scale with $(1-\pi_n)$; ratio unchanged (check 7). $\pi_n=1$ is outside the premise and handled by the convention (M1). |
| $\tau_n\to0$, $\sigma_n$ fixed | $t^*\to\mp\infty$; the identity still holds; the bound diverges like $\tau^{-2}$ and the loss stays bounded (check 7). $\tau_n=0$ is excluded (M2). |
| $s_n$ small ($\tau=\sigma\to0$, $\mu=0$) | $w\sim1/s$; the bound grows and the loss shrinks; the inequality holds (check 7). |
| $\sigma_n=0$ | $t^*=0$; closed form = integral ≤ bound (checks 3, 7). |
| $\tilde t=t^*$ | Loss = bound = 0. |
| $\tilde t$ beyond $t^*$ (either side) | Loss ≥ 0 in all 200k random draws; no bound violation; max loss/bound = 1.000000, approached at $\mu=0$ with small offset (check 5). |
| Ties ($V'$ zero only at $t^*$) | Unique maximiser; no ties for $\tau>0$. All rules tie only for $\tau=0,\mu=0$ (remark l.20). |
| Certain no-op "by convention" | See M1. |

---

## 3. Independent re-derivation

Write $\tilde t=t^*+\delta$. Then
$$L(\delta)=(1-\pi)\frac{\tau^2}{s^2}\int_0^{\delta}f(t^*+v)\,v\,dv\quad(\text{for either sign of }\delta).$$
- Global bound: $f\le(s\sqrt{2\pi})^{-1}$ gives $L\le(1-\pi)\tau^2\delta^2/(2\sqrt{2\pi}s^3)=w\delta^2$. This matches the paper.
- Local expansion: $f'(t^*)=-\frac{t^*-\mu}{s^2}f(t^*)=\frac{\mu}{\tau^2}f(t^*)$, because $t^*-\mu=-\mu s^2/\tau^2$. Hence
$$L(\delta)=(1-\pi)\frac{\tau^2}{s^2}f(t^*)\Big[\frac{\delta^2}{2}+\frac{\mu}{\tau^2}\frac{\delta^3}{3}+O(\delta^4)\Big],\qquad \frac{L(\delta)}{w\delta^2}\to s\sqrt{2\pi}f(t^*)=\exp\Big(-\frac{\mu^2s^2}{2\tau^4}\Big).$$
Checks 6 and 9 confirm this numerically: the relative error falls from ~1e-2 at $O(\delta^2)$ to ~5e-5 at $O(\delta^3)$ for $\delta=0.02$.
- Exact closed form of the integral: $\int_a^bf(u)(t^*-u)\,du=(t^*-\mu)[\Phi(z_b)-\Phi(z_a)]+s[\phi(z_b)-\phi(z_a)]$. Equivalently, $L=(1-\pi)[V(t^*)-V(\tilde t)]$ with $V$ from P1. Checks 3 and 5 confirm agreement.

---

## 4. Numerical check

Pure Python (`math`, `random`; scipy unavailable).
Scripts: `/private/tmp/claude-501/-Users-wongdowling-Documents-agent-paper-B/b0c505ad-0094-43fe-9d7e-1e99af367233/scratchpad/threshold_check.py` and `/private/tmp/claude-501/-Users-wongdowling-Documents-agent-paper-B/b0c505ad-0094-43fe-9d7e-1e99af367233/scratchpad/cubic_check.py`.

### Code (threshold_check.py)
```python
import math, random
SQ2PI = math.sqrt(2*math.pi)
phi = lambda z: math.exp(-z*z/2)/SQ2PI
Phi = lambda z: 0.5*math.erfc(-z/math.sqrt(2))

def V(t, mu, tau, sig):
    s = math.sqrt(tau**2+sig**2); z = (t-mu)/s
    return mu*Phi(-z) + tau**2/s*phi(z)

def tstar(mu, tau, sig): return -mu*sig**2/tau**2

def loss_closed(tt, pi, mu, tau, sig):
    return (1-pi)*(V(tstar(mu,tau,sig),mu,tau,sig) - V(tt,mu,tau,sig))

def loss_integral(tt, pi, mu, tau, sig, n=20000):
    # (1-pi) tau^2/s^2 |int_{tt}^{t*} f(u)(t*-u) du| by Simpson
    s = math.sqrt(tau**2+sig**2); ts = tstar(mu,tau,sig)
    a, b = tt, ts
    if a == b: return 0.0
    h = (b-a)/n
    f = lambda u: phi((u-mu)/s)/s*(ts-u)
    S = f(a)+f(b)+sum((4 if i%2 else 2)*f(a+i*h) for i in range(1,n))
    return (1-pi)*tau**2/s**2*abs(S*h/3)

def bound(tt, pi, mu, tau, sig):
    s = math.sqrt(tau**2+sig**2)
    w = (1-pi)*tau**2/(2*SQ2PI*s**3)
    return w*(tstar(mu,tau,sig)-tt)**2

def mc_loss(tt, pi, mu, tau, sig, N=400000, seed=1):
    # simulate the mixture: no-op w.p. pi (H=0, Delta=0); optimal rule keeps iff m>0 i.e. H>t* on H!=0
    rng = random.Random(seed); s2 = tau**2+sig**2; ts = tstar(mu,tau,sig)
    acc = 0.0
    for _ in range(N):
        if rng.random() < pi: continue      # both rules earn 0 on a no-op
        d = rng.gauss(mu,tau); h = d + (rng.gauss(0,sig) if sig>0 else 0.0)
        acc += d*((h>ts) - (h>tt))
    return acc/N
# ... sections 1-8 as in the script file: MC of V, grid argmax, closed vs integral vs MC vs bound,
# figure check, 200k random sweep, local ratio, edge cases, population averaging/decomposition.
```
(The full script, including all printed sections, is in the file named above.)

### Output
```
== 1. V formula vs Monte Carlo (E[Delta 1{H>t}]) ==
mu=1 tau=1 sig=1 t=0.3: V=0.93926  MC=0.94022
mu=-0.5 tau=0.7 sig=1.3 t=-0.2: V=-0.08006  MC=-0.07915
mu=0.2 tau=2 sig=0.5 t=1.0: V=0.78772  MC=0.78919

== 2. t* is the maximiser (grid search) ==
mu=1 tau=1 sig=1: t*=-1.0000 grid argmax=-1.0000
mu=-2 tau=0.5 sig=1: t*=8.0000 grid argmax=8.0000
mu=0.3 tau=1 sig=3: t*=-2.7000 grid argmax=-2.7000
mu=0 tau=1 sig=1: t*=0.0000 grid argmax=0.0000

== 3. loss: closed form vs integral vs MC, and bound ==
pi=0.0 mu=1 tau=1 sig=1 t~=1.0 t*=-1.000: closed=0.243032 integral=0.243032 MC=0.241714 bound=0.282095 ok=True
pi=0.0 mu=1 tau=1 sig=1 t~=-4.0 t*=-1.000: closed=0.024786 integral=0.024786 MC=0.025917 bound=0.634713 ok=True
pi=0.0 mu=1 tau=1 sig=1 t~=2.0 t*=-1.000: closed=0.565682 integral=0.565682 MC=0.565527 bound=0.634713 ok=True
pi=0.3 mu=-0.4 tau=0.8 sig=1.5 t~=0.5 t*=1.406: closed=0.011592 integral=0.011592 MC=0.010488 bound=0.014939 ok=True
pi=0.5 mu=2 tau=1 sig=0.3 t~=-1 t*=-0.180: closed=0.002154 integral=0.002154 MC=0.002174 bound=0.058930 ok=True
pi=0.9 mu=-1 tau=0.2 sig=0.1 t~=0.0 t*=0.250: closed=0.000000 integral=0.000000 MC=0.000000 bound=0.004460 ok=True
pi=0.0 mu=0.5 tau=1 sig=0 t~=1.0 t*=-0.000: closed=0.191462 integral=0.191462 MC=0.191585 bound=0.199471 ok=True
pi=0.2 mu=0 tau=1 sig=2 t~=0.7 t*=0.000: closed=0.006825 integral=0.006825 MC=0.006249 bound=0.006994 ok=True

== 4. figure check (mu=tau=sig=1, pi=0): offsets -3, +3 ==
offset -3: exact=0.0248 bound=0.6347
offset 3: exact=0.5657 bound=0.6347
figure readings: offset -3 exact=(26.2222-23)/130=0.0248; +3 exact=(96.5386-23)/130=0.5657; bound=(105.5127-23)/130=0.6347

== 5. random sweep: 0 <= loss <= bound ==
samples=200000 negative-loss=0 bound-violations=0 max loss/bound=1.000000

== 6. local ratio loss/bound as t~ -> t*  vs exp(-mu^2 s^2/(2 tau^4)) ==
mu=0 tau=1 sig=1 delta=0.01: ratio=0.999988 predicted=1.000000
mu=0 tau=1 sig=1 delta=0.001: ratio=1.000000 predicted=1.000000
mu=1 tau=1 sig=1 delta=0.01: ratio=0.370337 predicted=0.367879
mu=1 tau=1 sig=1 delta=0.001: ratio=0.368125 predicted=0.367879
mu=-0.5 tau=2 sig=1 delta=0.01: ratio=0.960885 predicted=0.961691
mu=-0.5 tau=2 sig=1 delta=0.001: ratio=0.961610 predicted=0.961691
mu=0.3 tau=0.5 sig=0.5 delta=0.01: ratio=0.703248 predicted=0.697676
mu=0.3 tau=0.5 sig=0.5 delta=0.001: ratio=0.698234 predicted=0.697676

== 7. edge cases ==
pi=0.9: loss=3.669e-02 bound=4.408e-02
pi=0.999: loss=3.669e-04 bound=4.408e-04
pi=0.999999: loss=3.669e-07 bound=4.408e-07
tau=0.1, mu=0.3, sig=1: t*=-3.000e+01 loss(t~=0)=1.1100e-01 bound(t~=0)=1.7686e+00
tau=0.01, mu=0.3, sig=1: t*=-3.000e+03 loss(t~=0)=1.1459e-01 bound(t~=0)=1.7950e+02
tau=0.001, mu=0.3, sig=1: t*=-3.000e+05 loss(t~=0)=1.1463e-01 bound(t~=0)=1.7952e+04
tau=sig=0.1, mu=0: w=7.052e-01*1 ; loss(t~=1)=2.821e-02 bound=7.052e-01
tau=sig=0.01, mu=0: w=7.052e+00*1 ; loss(t~=1)=2.821e-03 bound=7.052e+00
tau=sig=0.001, mu=0: w=7.052e+01*1 ; loss(t~=1)=2.821e-04 bound=7.052e+01
sigma=0, mu=1, tau=1, t~=0.5: closed=0.039788 integral=0.039788 bound=0.049868
t~=t*: loss=0.000e+00 bound=0.000e+00

== 8. population averaging and weighted-variance identity ==
c=-1.0000: E[loss]=0.054372 <= E[w(t-c)^2]=0.154255  decomposition=0.154255
c=0.0000: E[loss]=0.018822 <= E[w(t-c)^2]=0.111517  decomposition=0.111517
c=-0.0016: E[loss]=0.018822 <= E[w(t-c)^2]=0.111517  decomposition=0.111517
c=1.5000: E[loss]=0.091272 <= E[w(t-c)^2]=0.208179  decomposition=0.208179
first 3000: loss-minimising c=0.000, bound-minimising E_w[t]=0.001
```
(Section 8 uses a population with 10% certain no-ops, whose parameters are undefined and which get $w=0$ and $wt=0$, i.e. the convention in M1.)

### Output (cubic_check.py, local expansion)
```
== 9. local expansion L(d) ~ tau^2/s^2 [f(t*) d^2/2 + (mu/tau^2) f(t*) d^3/3] ==
mu=1 tau=1 sig=1 d=+0.1: exact=2.771e-04 O(d^2)=2.594e-04 relerr=+6.36e-02  O(d^3)=2.767e-04 relerr=+1.14e-03
mu=1 tau=1 sig=1 d=-0.1: exact=2.425e-04 O(d^2)=2.594e-04 relerr=-7.00e-02  O(d^3)=2.421e-04 relerr=+1.37e-03
mu=1 tau=1 sig=1 d=+0.02: exact=1.052e-05 O(d^2)=1.038e-05 relerr=+1.32e-02  O(d^3)=1.052e-05 relerr=+4.91e-05
mu=1 tau=1 sig=1 d=-0.02: exact=1.024e-05 O(d^2)=1.038e-05 relerr=-1.35e-02  O(d^3)=1.024e-05 relerr=+5.09e-05
mu=-0.5 tau=2 sig=1 d=+0.1: exact=6.803e-04 O(d^2)=6.863e-04 relerr=-8.87e-03  O(d^3)=6.806e-04 relerr=-4.60e-04
mu=-0.5 tau=2 sig=1 d=-0.1: exact=6.917e-04 O(d^2)=6.863e-04 relerr=+7.81e-03  O(d^3)=6.920e-04 relerr=-4.62e-04
mu=-0.5 tau=2 sig=1 d=+0.02: exact=2.741e-05 O(d^2)=2.745e-05 relerr=-1.69e-03  O(d^3)=2.741e-05 relerr=-1.84e-05
mu=-0.5 tau=2 sig=1 d=-0.02: exact=2.750e-05 O(d^2)=2.745e-05 relerr=+1.65e-03  O(d^3)=2.750e-05 relerr=-1.84e-05
mu=0.3 tau=0.5 sig=0.5 d=+0.1: exact=1.061e-03 O(d^2)=9.841e-04 relerr=+7.26e-02  O(d^3)=1.063e-03 relerr=-1.64e-03
mu=0.3 tau=0.5 sig=0.5 d=-0.1: exact=9.043e-04 O(d^2)=9.841e-04 relerr=-8.82e-02  O(d^3)=9.053e-04 relerr=-1.13e-03
mu=0.3 tau=0.5 sig=0.5 d=+0.02: exact=3.999e-05 O(d^2)=3.936e-05 relerr=+1.57e-02  O(d^3)=3.999e-05 relerr=-5.80e-05
mu=0.3 tau=0.5 sig=0.5 d=-0.02: exact=3.873e-05 O(d^2)=3.936e-05 relerr=-1.63e-02  O(d^3)=3.873e-05 relerr=-5.40e-05
```

Figure check: the exact-loss and bound curves in `figures/threshold.tex` (panel B, x-axis $\tilde t-t^*$) match the formulas at the ends of the axis: 0.0248, 0.5657 and 0.6347. The panel A line $m(H)=0.5H+0.5$ has its zero at $t^*=-1$, as the caption states.

---

## 5. Status vs what the proof establishes

- The appendix (l.6-8) and `app_theory_main.tex` claim: `app-threshold` is AI-checked, with its proof text reviewed later. `app-gap` and the dispersion paragraph "still await an independent proof check" (l.8; heading "(pending review)"; Figure caption "pending independent review"). Nothing is labelled author-checked or conjectured.
- What the proof establishes: both propositions and the dispersion bound are fully proved under their stated hypotheses (with M1 and M2 made explicit). They are exact statements, not approximations, so no statement needs to be downgraded to conjecture.
- This check can serve as the independent proof check that l.8 is waiting for. The "separate coordinator check" (l.8 `\TBD`) remains outstanding. The status text should not be changed to "author-checked". After acceptance, update l.8, the l.67 heading and the Figure caption, and resolve the l.6/l.8 tension (M4).

## 6. Proposed fixes (concise)
1. (M1) l.68: "Assign zero loss and weight there, and any finite $t$ (the products $w(t-c)^2$, $wt$, $wt^2$ then vanish)."
2. (M2) l.68: "Suppose $\tau_n>0$ almost surely, the premise of Proposition app-gap."
3. (M3, optional) l.85: "...cutoff that depends on a pre-execution edit kind $X$, with positive and finite within-kind weight..."
4. (M4) l.6/l.8, l.67 heading, Figure caption: align the status once this check is accepted.
5. (O1, optional) l.225: add "Since $\sigma_d>0$, $t^*=0$ iff $\mu=0$."
