# R1-PROOF-POLICY — coordinator re-derivation and edge case: Prop. app-gap (value of a per-proposal threshold), manuscript main 9c36565
AI proof check (fresh independent agent, 14 Dec; full report reports/20261214-proof-check-threshold-ai.md): CORRECT WITH MINOR FIXES (M1–M4).
**Coordinator re-derivation.** H = Δ+η ~ N(μ, s²); E[Δ | H=u] = μ + (τ²/s²)(u−μ) = (τ²/s²)(u − t*), t* = −μσ²/τ². V(t) = ∫_t^∞ E[Δ|H=u] f(u) du, so
V'(u) = −f(u)(τ²/s²)(u − t*): maximum at t*. V(t*) − V(t̃) = (τ²/s²) ∫ between t̃ and t* of f(u)|u − t*| du (both orders) — the proposition's identity.
With f ≤ 1/(√(2π)s) and ∫|u − t*| du = (t* − t̃)²/2 the bound τ²(t* − t̃)²/(2√(2π)s³) follows; multiply by (1−π) (a kept no-op pays 0). Agrees.
**Edge case (σ = 0).** t* = 0, s = τ; gap = ∫_0^{t̃} u f(u) du ≤ t̃²/(2√(2π)τ). Numeric: μ=−1, τ=0.3, σ=0, t̃=0.4 → gap 3.3e−5 ≤ bound 0.106. Further
numeric checks (t̃ on both sides of t*, large |t*| with small τ): 0 ≤ gap ≤ bound in all; t* is the grid argmax in all.
**Disposition.** Proposition holds as stated. Text fixes for Writer: M1 restore the π_n = 1 convention (products w(t−c)², wt, wt² defined as 0);
M2 state τ_n > 0 a.s. across the population in the offset paragraph; M3 X in c(X) is pre-execution information; M4 align the AI-checked list (l.6)
with the "pending review" labels (l.8 / heading) — app-gap now AI-checked + coordinator-checked under R1-PROOF-POLICY, not author-checked.
