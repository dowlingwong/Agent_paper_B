# Worker proof/implementation check — threshold-gap proposition

**Task.** `local/20261213-04`. **Manuscript pin.** `31a0483b0d455125d9d62ebbebf0e57942f878bd`.  
**Scope.** Read-only check of `prop:app-gap`, its prerequisites and the weighted decomposition. This is not the fresh independent acceptance and does not replace the coordinator spot check required by `R1-PROOF-POLICY`.

## 1. Exact texts reviewed

| File at the pin | SHA-256 |
|---|---|
| `sections/appendix.tex` | `7e94393e1192d990327df5212ec6b7a765cbc25b019c9cb6fa06ac4667efcc69` |
| `sections/theory.tex` | `17738eb383a4f1ed187c787c83173eaa2a262f795d2478e0b9919415a4173182` |
| `sections/app_theory_main.tex` | `7268425071ccb80d8bb6f8c3d86a01e36ebe0962da16620574c56178240b8022` |

The proposition is Appendix `prop:app-gap`; the main-text prerequisite is the Gaussian closed form of
`prop:onestep`; the weighted decomposition is the paragraph labelled `app:offset`.

## 2. Prerequisites and units

- Conditional on pre-execution information, the edit is inert with probability $\pi<1$ and otherwise
  $\Delta\sim\mathcal N(\mu,\tau^2)$ with $\tau>0$.
- $H=\Delta+\eta$ with independent $\eta\sim\mathcal N(0,\sigma^2)$; $s^2=\tau^2+\sigma^2>0$.
- The task cutoff $c$ (or $\tilde t$) is finite and measurable with respect to pre-execution information.
- The comparison is one common execution opportunity at a fixed run price. It is not a hard-budget or
  campaign-level value statement.
- $H,t,c,\mu$ have outcome units; $\tau,\sigma$ have the same units. The weight
  $w=(1-\pi)\tau^2/(2\sqrt{2\pi}s^3)$ has inverse-outcome units, so $w(t-c)^2$ has outcome units, matching value.

## 3. Per-proposal identity and bound

For the non-inert Gaussian component, the posterior mean is
$m(h)=\mu+\tau^2(h-\mu)/s^2$, which is positive exactly when $h>t^*=-\mu\sigma^2/\tau^2$. Therefore

\[
V(t^*)-V(\tilde t)=\int_{\tilde t}^{t^*}m(h)f(h)\,dh.
\]

Reversing the integration limits and the sign of $t^*-h$ gives the manuscript's absolute-value expression.
Since $m(h)$ has the sign of $t^*-h$ between the thresholds, the loss is nonnegative. Using
$f(h)\le1/(s\sqrt{2\pi})$ and
$\int_{\tilde t}^{t^*}|t^*-h|\,dh=(t^*-\tilde t)^2/2$ gives the stated upper bound. Multiplication by
$1-\pi$ is valid because inert decisions have zero value.

No algebraic discrepancy was found.

## 4. Weighted decomposition and zero-weight limit

For $0<E[w]<\infty$ and finite $E[wt^2]$, write $\bar t=E_w[t]$. Then

\[
E[w(t-c)^2]=E[w]\{E_w[(t-\bar t)^2]+(\bar t-c)^2\},
\]

because $E_w[t-\bar t]=0$. This is exactly the manuscript decomposition. If every weight is zero, the left
side is zero for every finite $c$ and no weighted mean is required; the text correctly treats this as a
limiting case outside the strictly positive-weight assumption.

No discrepancy was found. The decomposition bounds an average of per-opportunity upper bounds; it does not
bound the error of a fitted proxy or imply a positive gain from changing the rule.

## 5. Degenerate cases, ties and measurability

- $\sigma=0$ with $\tau>0$ gives $t^*=0$ and the same derivative/density proof with $s=\tau$.
- $\tau=0$ and $\pi=1$ are outside the per-proposal assumptions. The population zero-weight limit is the
  only stated extension.
- A finite threshold tie has probability zero under the non-inert Gaussian law. Tied decisions are therefore
  not a separate Gaussian case; the numerical stress tests include discrete/degenerate models only as
  explicitly labeled misspecification checks.
- Allowing $c$ to depend on the current outcome would violate pre-execution measurability. The numerical
  cases use fixed constants.

## 6. Implementation check

`r1/c3/threshold_gap_check.py` independently evaluates the closed form, adaptive quadrature of the posterior
mean, paired Monte Carlo payoff differences, the upper bound and the weighted decomposition. The frozen
spec was committed at `6f077f7c301e9aaaf31c5671230765024b9e04c1` before the million-draw run.

The corrected run passed all ten Gaussian cases, the population decomposition, the evaluated all-zero-weight
limit and the degenerate exact-tie check. Quadrature and closed form agreed within $10^{-12}$ absolute /
$10^{-10}$ relative tolerance; the tiny-variance relative error is $1.15\times10^{-16}$. Both MC criteria are
reported, inert disagreements exclude inert draws, and the positive tiny-variance tail ratio is retained. The
tiny-variance and identical cases were MC-underpowered as predeclared and were not used for the MC criteria.
The misspecification stresses are labeled outside the proposition.

## 7. Remaining review conditions

The manuscript itself still marks the cross-edit use of `prop:app-gap` as pending independent proof review,
a coordinator spot check, controlled numerical checks and a held-out fitted-proxy test. This worker check
closes none of those governance conditions by itself. Fresh review and the coordinator spot check remain
required before any main-text promotion.
