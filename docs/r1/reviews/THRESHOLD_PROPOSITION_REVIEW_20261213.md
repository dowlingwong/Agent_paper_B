# Independent review: threshold proposition (`prop:app-gap`), known-truth validation and §4C.3–4 draft

**Reviewed delivery.** writer/20261213-15 (card `local/20261213-04`, reassigned to the Writer in the Design role).
Report commits on `origin/coord/writer`: `4c4c20a3b`, `22f9ef1d8` (`reports/20261213-15-threshold-proposition.md`).
Package branch `writer-20261213-15-threshold-proposition`, tip `18891b41b9cadf6f34ef82a5187a0e1d81920a46`,
base `99abe5f2c309c5a2f41f7604e8aff69c9e60ed0a`. Package folder `docs/r1/proposals/threshold_proposition_20261213/`.
**Manuscript.** paper_B_manuscript main `5349b60e85d95544cbdc7405d203b79fb7e9fd2f` (card pin). The Writer pinned
`31a0483b0d`; I hashed the relevant text at both revisions and it is byte-identical (`prop:app-gap` through
`app:offset`, its proof, `sections/theory.tex`, and the `app_results_main.tex` paragraph at line 141), so every finding
below applies to `5349b60e`. Line numbers refer to `5349b60e`.
**Governing.** `canon/PAPER_B_PLAN.md` "Candidate proposition for the main text"; runbook
`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md` §4C; `docs/r1/PLAN.md` R1-PROOF-POLICY.
**Reviewer.** Claude (fresh agent; did not write any part of the delivery). 13 December 2026. Mac CPU only; no servers,
no data, no protected paths. Scratch worktree `~/.paperb-coordinator/rev-threshold-20261213` (detached at `18891b41b`).

This review is **not** the R1-PROOF-POLICY check. Section 6 says what that check still needs.

## Verdict

**ACCEPTED WITH REQUIRED MANUSCRIPT CHANGES.**

- The mathematics is correct. I re-derived the gap identity, the upper bound, the weighted decomposition, the
  zero-weight case and the σ = 0 edge case independently (SymPy and 40-digit mpmath, through a route that does not use
  the posterior mean or `r1.c3.rules`). No sign, factor or unit error in `prop:app-gap` or `app:offset`.
- The validation is valid against its own freeze. The freeze was committed **and pushed** before the implementation
  and before any output file existed. My rerun reproduces both CSVs **byte for byte** and reports no failures. Every
  frozen criterion is met. The Monte Carlo z-scores behave as expected.
- The manuscript has **six discrepancies** (Section 4). Two are substantive: "A2's constant threshold" is false for five
  of the seven G2 tasks, and the claim that an over-smoothed forecast "understates the room for improvement" is false
  as a general statement (counterexample in §4, D2). The rest are definitional gaps that the proof-policy check would
  otherwise flag.
- The §4C.3–4 draft is a sound starting point and correctly labels the development check exploratory. It needs
  amendments before any authorization. The main ones are a proxy that is mechanically dominated by small-τ forecasts, a
  noise-scale confound between the full and static rules, and leakage through repeated configurations (Section 5).

The proposition can go forward to the R1-PROOF-POLICY checks **for the appendix**, after the wording changes D1–D6
are applied. Main-text promotion also needs the §4C held-out evidence, which does not exist yet.

## 1. Independent re-derivation

Script and output: `docs/r1/reviews/threshold_proposition_review_20261213/rederive.py` and `rederive_output.txt`
(Python 3.11.5, SymPy 1.11.1, mpmath 1.3.0; about 3 minutes on CPU). The script imports neither `r1.c3.rules` nor the
Writer's `validate.py`.

| Check | Method | Result |
|---|---|---|
| V′(t) = −f(t) m(t) with m(h) = μ + (τ²/s²)(h − μ) | symbolic, from the `theory.tex` definition of V | residual 0 |
| m(h) = (τ²/s²)(h − t\*), t\* = −μσ²/τ² | symbolic | residual 0 |
| V(t\*) − V(c) = (τ²/s²) ∫_c^{t\*} f(u)(t\* − u) du (signed, either order) | symbolic: the difference vanishes at c = t\* and has zero c-derivative | identity holds |
| Absolute value in `prop:app-gap` | the integrand f(u)(t\* − u) has the sign of t\* − u on the whole interval | ≥ 0 in both orders |
| Bound: max f = 1/(s√(2π)), ∫\|t\* − u\| = d²/2 | symbolic | (1 − π)τ²d²/(2√(2π)s³) |
| σ = 0 | symbolic: t\* = 0, identity residual 0 | holds (see D4) |
| Decomposition Σq_k w_k(t_k − c)² = W{Var_w(t) + (E_w t − c)²}, three generic types, unequal q and w | symbolic | residual 0 |
| Bound-minimising constant | symbolic | c = E_w[t] |
| All weights zero | symbolic | direct sum 0 |
| Exact loss by an independent route: (1 − π)E[Δ(1{H > t\*} − 1{H > c})], integrating over Δ with η analytic | 207 parameter sets (7 fixed, including the manuscript figure, ±12 tails, σ = 0, tiny τ, small τ with μ ≠ 0; 200 random, about half with σ = 0 and about half with π > 0) | max relative difference from the manuscript integral 1.2e−15; **0 violations** of 0 ≤ L ≤ U; min U/L = 1.0015 |
| Oracle c = t\* | same route | 3.7e−36 (numerical zero) |
| π = 1 | same route | exactly 0 |

Manuscript figure (μ = τ = σ = 1, π = 0, c = 1): L = 0.2430324791, U = 0.2820947918, matching the Writer's 0.24303
and 0.28209. Tails c = ±12 with t\* = 0: U/L = 36.0.

Three further results bear on interpretation (used in D2, D3 and Section 5):

1. **Bound-optimal is not loss-optimal.** Two equally likely types (μ, τ, σ) = (−0.5, 1, 1) and (2, 0.6, 1). The
   bound is minimised at the weighted centre c = −1.868, where the exact mean loss is 0.1701. The loss-minimising
   constant is c = −0.152, with mean loss 0.0350, about a fifth. The weighted centre is a statement about the bound,
   not a recommended constant.
2. **Small τ with μ ≠ 0 makes the bound explode.** At μ = 0.3, σ = 1, c = 0: τ = 0.15, 0.05, 0.01 give
   L = 0.107, 0.114, 0.115 but U = 0.77, 7.2, 179.5. The bound scales like μ²σ⁴/(τ²s³), while L stays below |μ|.
   The delivery's grid covers tiny τ only with μ scaled so that t\* stays at 1 (type 145), so this regime is
   untested there. My check covers it, with no violation, but it matters for the fitted proxy (Section 5).
3. **Smoothing can raise the bound.** Types (μ, τ) = (0.5, 1) and (−0.05, 0.1), σ = 1, c = 5, equal probability.
   The sharp forecast gives t\* = (−0.5, 5) and mean bound 1.067. Pooling both to the mixture moments
   (μ̄ = 0.225, τ̄² = 0.581) gives t\* = −0.388 and mean bound 1.692. The thresholds have zero spread after pooling,
   yet the estimate rises because the weight and the centre move.

## 2. Freeze order and rerun

**Commit, push and file-time evidence** (Writer clone
`~/Documents/agent_paper_B-workers/writer/.writer-round-20261213-threshold.lJ8DQR6K`, read-only inspection):

| Event | Time (+0100) | Evidence |
|---|---|---|
| Branch created from `99abe5f2c` | 11:35:35 | HEAD reflog |
| FREEZE.md committed (`0dc21bcbc`) | 11:36:37 | commit and reflog; file mtime 11:36:37 |
| FREEZE pushed to origin | 11:36:44 | remote-tracking reflog "update by push" |
| validate.py committed (`b5372d313`) | 11:37:23 | commit; file mtime 11:37:23 |
| output/types.csv, groups.csv written | 11:37:26 | file mtimes (after the implementation commit) |
| outputs committed (`f2bfa9c7f`) | 11:37:50 | commit |
| README, DESIGN (`b7fd42b14`, `18891b41b`) pushed | 11:42:21 | remote reflog |

- FREEZE.md is unchanged from `0dc21bcbc` to the tip (empty diff). validate.py is unchanged from `b5372d313` to the
  tip. SHA-256 values match the delivery report (FREEZE `410e37cf…`, validate.py `a699ec07…`, types.csv `bce512c6…`,
  groups.csv `31a30bcb…`).
- A search of the Writer workspace and `/private/tmp` found no copy of `types.csv`, `validate.py` or `FREEZE.md` older
  than the freeze commit.
- **Limit.** The 46 s between freeze and implementation commits means the script was drafted before the freeze was
  committed. I cannot exclude an unrecorded exploratory run in agent memory. The risk of tuning is low: the criteria
  are fixed in advance, the tolerance (6 SE) was not approached (max 2.85 SE), the seeds are fixed by formula, and the
  quadrature checks are deterministic.

**Rerun.** In the scratch worktree:
`PYTHONPATH=. python docs/r1/proposals/threshold_proposition_20261213/validate.py ~/.paperb-coordinator/rev-threshold-20261213-out`
gave `151 types, 74 decompositions, failures: []` in 3.0 s wall (so the 27 s gap before the results commit is
plausible). `diff` against both committed CSVs is empty. `r1/tests/test_c3_rules.py`: 18 passed. The branch changes
nothing under `r1/`, so the Writer's two matched full-suite runs could not have shown a difference. They are harmless
but were not needed.

## 3. Results against the frozen criteria

| Frozen criterion (FREEZE.md) | Result | Assessment |
|---|---|---|
| 1. Quadrature error ≤ 1e−10; agreement ≤ 1e−11 + 1e−11·max with the signed value difference, `gap_exact`, `gap_bounds` | max quadrature error 4.2e−14; max \|loss − value_diff\| 5.9e−16; no implementation failure | met |
| 1. Exact zero L, U and simulated difference for identical rules and all-inert | 49 rows with L = U = 0; row 148: L = U = mc = 0, nonzero 0, while the rules disagree on all 500,000 draws | met |
| 1. Zero gap at c = t\* for every type | passed in all 150 in-model rows | met |
| 1. Tails U > 10 L > 0 | U/L = 36.0 at c = ±12 | met (looseness shown) |
| 2. Decomposition for each pair, the unequal pool and zero mass | 74/74; max \|direct − decomposed\| = 0.0 | met, but weak coverage (below) |
| 3. \|mean − L\| ≤ 6 SE + 1e−11, theoretical SE from the integrated second moment | 102 rows with SE > 0: mean z = −0.19, SD 0.97, max \|z\| = 2.85; 4 rows with \|z\| > 2 against an expected 4.6. Empirical/theoretical SE within 3.4% where at least 100 payoffs are nonzero | met; the z-distribution is healthy |
| 3. Flag sparse and low-resolution rows | sparse flag on 53 rows (mostly the exact-zero rows); unresolved 44, 45, 145; mc > U in 96, 104, 120 and 145, all within sampling error, with no exact L > U | met and correctly disclosed |
| 4. Misspecification stress: nominal −1 against c = 1 under H = D + E + 2 | L = −0.02230, mc = −0.02272, SE 0.00031 (z = −1.37), both negative; kept out of the theorem checks | met |
| Strict ties, τ = 0 rejection | oracle tie and nextafter checked in code; τ = 0 raises | met |

**Weaknesses that do not fail the freeze:**

- (a) The unequal-weight decomposition is nearly degenerate. Its pool mixes types with t\* = 0, 0, 1 and −1, but the
  t\* = 1 type has w ≈ 1.5e−9 and the inert type has w = 0. Var_w is therefore 8e−9 and the variance term is not
  exercised. In the 72 grid pairs the weights are equal within each pair. Unequal weights with a nonzero variance term
  were never tested numerically. My symbolic check 1f closes this gap.
- (b) The static-cutoff tie check (`H > c` against `rules.keep` with nextafter) was run ad hoc (README "Reproduction").
  It is not in the frozen script or its output. Re-runnable evidence covers only the oracle-side tie.
- (c) "Tail thresholds" are represented by tail constants (c = ±12 with t\* = 0), not by a type threshold t\* deep in
  the tail of f. My cases 2.5 and 2.6 (t\* = ∓13.3, c = 0) cover the latter, with no violation.
- (d) Only one misspecification is tested (observation bias). The earlier Local package's narrow-signal and discrete
  stresses complement it. The two packages share the seed input 20261213 and must not be pooled, as the Writer says.

## 4. Discrepancies with the manuscript (`5349b60e`)

| ID | Location | Discrepancy | Severity |
|---|---|---|---|
| **D1** | `app_results_main.tex:141` ("against A2's constant threshold"); `appendix.tex:391` (caption of `tab:app-dispersion`) | A2's forecast is constant per node, but its threshold is not. The controller uses `sigma_cmp[kind]` (`r1/c3/control.py:218–222`; adapter `r1/c3/d3/adapter.py:372–381`), and offline evaluation uses the per-row `sigma_cmp` (`r1/c3/offline_eval.py:272`, `dataset.py:576`). In `docs/r1/reports/d3_g2_20261127/d3_constants.json`, σ_local ≠ σ_structural for breast-w, climate, credit, ionosphere and sonar (climate 0.005472 against 0.064194). Only digits and tabular coincide. So t\_A2 = −μσ_kind²/τ² takes two values per task wherever μ ≠ 0. In the closed loop, A2's E2 step also runs the KG verification policy (`control.py:264–281`), so its retention is not a single-threshold rule there. `prop:app-gap` still applies per opportunity, because edit kind is known before execution. The fixed-c decomposition of `app:offset` does not apply: with c(kind) the bound is E[w(t − c(kind))²], which has to be decomposed within kind. | substantive |
| **D2** | `app_results_main.tex:141` ("A forecast that is too smooth understates the spread … and so understates the room for improvement.") | False as a general statement. Smoothing changes the centre and the weights as well as the spread, and the estimate is an upper bound, not "room". Counterexample in §1, item 3: full pooling raises the mean bound from 1.067 to 1.692. | substantive |
| **D3** | `appendix.tex:67–73` (`app:offset`) | (i) Var_w(t) is never defined. State Var_w(t) = E_w[(t − E_w[t])²] = E[w(t − E_w[t])²]/E[w], the population (not n − 1) variance under probability × w weights. (ii) The paragraph proves the identity for the bound but never states the averaged inequality it supports: E[V\*_n − (1 − π_n)V(c)] ≤ E[w(t − c)²], for a constant c and true conditional parameters. (iii) The c that minimises the bound (E_w[t]) is not the best constant. Optional sentence (§1, item 1). | definitional |
| **D4** | `appendix.tex:229` (proof of `prop:app-gap`) together with `appendix.tex:16` | The proof integrates "the derivative from the threshold proof", but `prop:app-threshold` assumes σ_d > 0, while `prop:app-gap` inherits σ_n ≥ 0 from `prop:onestep`. The identity V′ = −f m does hold at σ = 0 (check 1e), so the result is right, but the cited premise does not cover that case. Notation also switches between σ_d and σ_n. | minor gap (a proof-policy check would flag it) |
| **D5** | `appendix.tex:71` ("If all weights vanish … This limiting case lies outside the strictly positive weights above.") | With τ_n > 0, w = 0 if and only if π_n = 1. That violates the premise π_n < 1 of both `prop:app-gap` and the closed form of `prop:onestep`. The zero loss there follows from the no-op value (every keep pays 0), not from the proposition. The same applies to π_n = 1 opportunities inside a population with E[w] > 0. Say so explicitly. | definitional |
| **D6** | `appendix.tex:58–64` (statement) | The comparator rule ("keep when H_n > t̃") is only implicit through V(t̃). The static rule's handling of the no-op atom (it keeps H_n = 0 when t̃ < 0, which pays 0) is likewise implicit. One clause fixes both. | wording |

**No discrepancy found** in: the non-inert mixture (f_n is the conditional non-no-op density, multiplied by 1 − π_n
once); pre-execution measurability (t̃ is O_n-measurable); the variance convention (τ_n and σ_n are standard
deviations, and s_n² = τ_n² + σ_n², consistent with `r1/c3/rules.py`); units (w is in inverse gain units, while t, c,
L and the bound are in gain units; normalising by σ_node is consistent); the sign and the absolute value; the
manuscript figure and the dashed bound; the status lines at `appendix.tex:6–8` and the figure caption ("pending
independent review"). The plan's "R(t̃) − R(t\*)" equals the manuscript's V\*_n − (1 − π_n)V(t̃), with π ↔ π_n and
σ ↔ σ_n.

### Recommended wording

Statement (`prop:app-gap`), D6 and D4:

> In the closed form of Proposition~\ref{prop:onestep}, with $\tau_n>0$, $\sigma_n\ge0$ and $\pi_n<1$, let $\tilde t$ be any finite threshold that is measurable with respect to the pre-execution information, and compare the rule that keeps when $H_n>\tilde t$ (a kept no-op pays $0$). Let $f_n$ be the $\mathcal N(\mu_n,s_n^2)$ density. Then … [display unchanged].

Proof, D4: insert after the first sentence: "The identity $V'(t)=-f(t)\,\mathbb E[\Delta\mid H=t]$ holds also for $\sigma_n=0$, where $t^*_n=0$."

`app:offset`, D3 and D5:

> Consider a common population of execution opportunities and a constant cutoff $c$ fixed before execution. Write $t=t^*_n$ and $w=(1-\pi_n)\tau_n^2/(2\sqrt{2\pi}\,s_n^3)$, with $w=0$ for an opportunity that is a no-op with probability one; such opportunities lose nothing under any keep rule. Averaging Proposition~\ref{prop:app-gap} gives $\mathbb E[V^*_n-(1-\pi_n)V(c)]\le\mathbb E[w(t-c)^2]$. For $0<\mathbb E[w]<\infty$ and finite $\mathbb E[wt^2]$, let $\mathbb E_w[X]=\mathbb E[wX]/\mathbb E[w]$ and $\mathrm{Var}_w(t)=\mathbb E_w[(t-\mathbb E_w[t])^2]$. Then $\mathbb E[w(t-c)^2]=\mathbb E[w]\{\mathrm{Var}_w(t)+(\mathbb E_w[t]-c)^2\}$. If $\mathbb E[w]=0$, every opportunity is a no-op almost surely and the bound and the loss are both zero. The bound is smallest at $c=\mathbb E_w[t]$, but the loss need not be. A cutoff that depends on pre-execution features, such as the edit kind, needs $\mathbb E[w(t-c(X))^2]$ instead.

`app_results_main.tex:141`, D1 and D2: replace "against A2's constant threshold" with "against a fixed task threshold
(A2's threshold depends on the edit kind through the comparison noise; we report it separately by kind)". Replace the
smoothing sentence with: "Smoothing changes the spread, the weights and the centre of the thresholds together, so its
effect on this estimate has no fixed sign." Make the same change in the `tab:app-dispersion` caption.

## 5. Assessment of the §4C.3–4 draft (DESIGN.md)

**What is right.** The draft covers training-only refits of both rules; root-grouped 3-fold cross-fitting with both
memory modes and the whole history held out together; cutpoints frozen from out-of-fold training scores; the same
observation and run charge for both rules; raw signed payoffs including agreements (Z = 0); root-then-edit weighting
that does not count visits as replicates; the development stage labelled exploratory because of prior exposure;
LADDER kept separate; a stop-on-discrepancy inventory; and a metadata-only first stage capped at one CPU-hour. The
falsification statement is correct: with adequate support and calibration, a wholly negative high-minus-low interval
contradicts the prediction, an interval crossing zero leaves it unresolved, and a positive gradient with two negative
stratum means is reported as such. The precision arithmetic is right: half-width 1.96 S/√(7n) gives n = 14, 55 and
220 for S = 0.25, 0.5 and 1 at a half-width of 0.05.

**Required amendments before any authorization:**

1. **The proxy is dominated by small τ (leakage of scale into rank).** P = w(t − c)² grows like μ²σ⁴/(τ²s³)
   (§1, item 2). The τ floor is 0.15 σ_node, and on climate σ_structural ≈ 11.7 σ_node, so the floor puts structural
   edits in the high stratum almost mechanically, at bound/loss ratios in the hundreds. Make the **plug-in exact gap**
   L̂ = (1 − π̂)[V(t̂; μ̂, τ̂, σ) − V(c; μ̂, τ̂, σ)] (`rules.gap_exact`) the primary score, or a co-primary with P, with
   strata and cutpoints frozen for each. L̂ is bounded by |μ̂| and estimates the quantity that is actually realised.
2. **Noise-scale confound.** The primary static cutoff uses σ_node, while the full rule uses σ_cmp(kind). For five of
   the seven tasks, the full-minus-static switch then partly reflects the noise kind rather than the forecast. A
   forecaster that returned the task prior would still switch. Make the primary static reference the training-only
   prior with σ_cmp(kind) (that is, c(kind)), or report the gradient within kind as a co-primary result. Keep the
   σ_node constant as the secondary "deliberately static" rule.
3. **Leakage through repeated configurations and shared label seeds.** The draft asks only to disclose repeated
   configurations across roots. If a development edit's configuration (same task, same edit, same incumbent hash)
   appears among the training rows with its five-seed label, the forecaster has seen that outcome's label noise.
   Require a primary analysis that excludes such matches, or a sensitivity analysis with the match rate reported
   beforehand. The check that seeds 7001–7005 did not inform H (already in the draft) must be a hard stop, not a
   disclosure.
4. **Prior selection of the A3 recipe on development.** The A3 recipe (80 rounds, defaults) was selected and calibrated
   on Sweep 2 development instances (`app_design.tex:192`). The draft labels the development check exploratory, which
   is correct. Add that no development result, of any sign, may be cited as support. Name the support in advance as
   prospective-only.
5. **Expected support on development is likely too thin to estimate G.** The earlier replay gives about 8.6 edits per
   start and about 15% disagreements (24 of 158). Three development starts per task then give roughly 26 edits per
   task, 9 per tertile and 1–2 nonzero Z per extreme stratum. Predeclare that G will be reported as "unestimable" or
   descriptive per task. Define "contributing start" (at least one eligible edit in the stratum, or at least one nonzero
   Z) in the ≥ 20 floor for the prospective block, and require both counts.
6. **A sharper second prediction.** Under calibration, E[Z | stratum] ≈ mean L̂ in that stratum, and it must not
   exceed the mean P. Predeclare a per-stratum calibration comparison of realised mean Z against mean L̂ and mean P. A
   realised gain clearly above the mean P contradicts the model, not the theorem. A clearly negative overall mean Z
   says the fitted full rule loses to the static one, whatever the gradient. Report both with the same interval method.
7. **Noise provenance.** The draft says "verify the noise source predates the scoring targets". The G2 source is
   `results/r1/noise/D28_REPAIR_20261027/summary.json` (pinned in `d3_constants.json`). Pin its SHA-256 in the manifest
   and confirm that it uses noise-floor runs, not development label blocks.
8. **Cutpoint drift.** The cuts come from out-of-fold fits, but the development scores come from the all-training fit.
   Report the share of development scores in each stratum against the nominal 1/3, and predeclare that a share
   outside [0.2, 0.47] in any task triggers a descriptive-only label.

None of these touches data. All can be added to DESIGN.md before the proposed R1-THRESHOLD-INVENTORY decision. The
inventory stage itself (metadata only, one CPU-hour, no target values) is appropriately scoped and carries no leakage
risk if it returns counts and hashes only.

## 6. R1-PROOF-POLICY: what is still needed (this review does not satisfy it)

- **(a) Independent AI proof check.** A successor to `docs/r1/theory/author_packets_20261122/AI_PROOF_CHECK_APPENDIX_20261123.md`
  must rate the **current** text "ready" (as written, or after proposed changes that are then applied), with nothing
  rated a gap or false. Scope: the statement of `prop:app-gap` (re-worded per D6 and D4), its proof text (added after
  the 23 Nov check, per `appendix.tex:8`), and the `app:offset` decomposition, which has never had a proof check and
  is marked "pending review". The checker should be handed the code and text, not this verdict.
- **(b) Coordinator spot check.** The coordinator must re-derive at least the key identity or inequality and one edge
  case (σ = 0 or π = 1 are natural choices), record what was checked and the result in the same folder, and find no
  disagreement with (a).
- **(c) Status text.** Update `appendix.tex:6–8` and the figure caption to name the exact status ("AI-checked under
  R1-PROOF-POLICY"; never author-checked), and remove "pending review" only after (a) and (b).
- **Main-text promotion** additionally needs, per the plan and §4C.5, interpretable held-out evidence with
  uncertainty. Today there is none: the real-data study is an unrun draft. Until then, keep the full statement in the
  appendix and the qualified paragraph in `theory.tex:27–36`, which is already correctly cautious.

## 7. Notes on the delivery report

- The claims I checked are accurate: the 0.24303 and 0.28209 figure values; the 36× tail ratio; 2.848 SE as the
  largest deviation; rows 96, 104, 120 and 145 above the proxy within error; equal bounds 0.070524 with losses
  0.062399 and 0.045182 (groups 32 and 34); the stress row at −0.02230; all hashes; 18 rule tests passing.
- The README's A2 finding is confirmed independently (D1). Its smoothing caution matches D2.
- The reconciliation with Local's package (`6e82a785c`, review `e6076a8b4`) is appropriate. The two records should
  stay separate, and this review covers only the Writer's extension.

## Reproduction

~~~sh
# validation rerun (research root at 18891b41b)
d=docs/r1/proposals/threshold_proposition_20261213
PYTHONPATH=. python "$d/validate.py" <new-empty-dir> && diff "$d/output/types.csv" <new-empty-dir>/types.csv
# independent re-derivation (no repository imports)
python -I docs/r1/reviews/threshold_proposition_review_20261213/rederive.py
~~~

| File | SHA-256 |
|---|---|
| threshold_proposition_review_20261213/rederive.py | `fd346c98216d3c51f0f3a52bc33643c774da3f99c62493da6680af646bec3e53` |
| threshold_proposition_review_20261213/rederive_output.txt | `a9f894b81e5e5b8d650dc9ddd6c2605ca7b60e3494e5d464033e1422636d317f` |

## Re-check 13 Dec

**Scope.** writer/20261213-29 (report `cb092154c` on `origin/coord/writer`). Manuscript branch
`writer-20261213-29-threshold-fixes` at `cbe40fb2665be3229102756238ab6a4f10ab7001` (two commits on `5349b60e`; only
`sections/appendix.tex`, `sections/app_results_main.tex` and a comment in `generated/numbers.tex` changed). Research
branch `writer-20261213-29-threshold-design` at `09a4a9a309c7183584d3e1b125c71f010c238994` (only DESIGN.md changed).
File hashes match the Writer's report: appendix.tex `0da69c18…`, app_results_main.tex `2bf6530f…`; `theory.tex` is
unchanged (`17738eb3…`).

**Verdict: ACCEPT.** One optional edit is listed below.

| Item | Where (cbe40fb2) | Against §4 | Result |
|---|---|---|---|
| D1 | `app_results_main.tex` 141–143; `tab:app-dispersion` caption; numbers.tex comment | "A2's constant threshold" removed everywhere. The comparator is a fixed task threshold with keep when H_n > c. A2's noise depends on kind (5/7 tasks, verified earlier). Closed-loop A2 can verify. | done |
| D2 | `app_results_main.tex` 143; caption | "no fixed sign" sentence, matching the recommendation; the erroneous sentence is removed | done |
| D3 | `appendix.tex` 68–85 | Var_w defined (population, E_w); averaged inequality stated for a constant c; bound-minimiser ≠ loss-minimiser; kind-dependent c(X) handled within kind | done |
| D4 | proof, `appendix.tex` 239–245 | The proof is now self-contained: V′(u) = f_n(u)(τ²/s²)(t\* − u), plus a σ_n = 0 sentence. It no longer cites the σ_d > 0 proof. Verified against my checks 1a, 1c and 1e. | done |
| D5 | `appendix.tex` 68 | w = 0 ⇔ π_n = 1 (τ_n > 0), outside the premise, zero by the no-op argument; E[w] = 0 ⇒ both sides 0 | done |
| D6 | `appendix.tex` 58–65 | σ_n ≥ 0, "keeps when H_n > t̃", "a kept no-op pays zero", s_n² defined | done |
| Placement and status | `appendix.tex` 8; "(pending review)" heading; `theory.tex` figure caption | The proposition and decomposition stay in the appendix. The main text is unchanged. The status note now says that the current statement, proof and extension await the independent proof check and the coordinator check, and that known-parameter checks do not establish held-out prediction. This is accurate and claims no author check. | done |
| New mathematics | whole diff | No claim beyond those derived or recommended in §1/§4. Every new sentence is covered: the σ = 0 derivative, the averaged inequality, both-sides-zero, within-kind decomposition, and the empirical 5/7 count. | none found |

**Optional edit (not blocking).** `appendix.tex` line 68: "with $t=0$ by convention" is unnecessary. t\*_n = −μ_nσ_n²/τ_n²
is defined whenever τ_n > 0, and a zero-weight term contributes nothing whatever t is. It also reads as overriding
"write t = t\*_n" two sentences earlier. Delete the clause, or say "(t is irrelevant there)".

The dropped (NF)/(NI) sentence in `app_results_main.tex` is acceptable. The new text says the estimate covers neither
screening nor later reinvestment, and it remains per proposal.

**§4C draft (DESIGN.md revision 2): amendments complete.**

| # | Amendment | Result |
|---|---|---|
| 1 | Fitted exact gap L̂ is the sole primary score; P is diagnostic; frozen 0 ≤ L̂ ≤ P check; floor hits by kind | done |
| 2 | Primary static cutoff is c(X) = −μ₂σ_cmp(X)²/τ₂² with the same σ as the full rule; c₀ with σ_node is secondary | done |
| 3 | Repeated (task, incumbent, candidate) triples excluded before scoring, with match fractions published; label-seed overlap or unprovable separation is a hard **stop**; fresh audit registry for prospective roots | done |
| 4 | Development is descriptive only, and no result of either sign supports or refutes the prediction | done |
| 5 | Planning density stated (about 26/task, 9/third, 1–2 switches/extreme); "contributing start" defined (B(r,k) > 0) with switch and nonzero-payoff counts also reported | done |
| 6 | Paired calibration intervals for Z/d − L̂ and Z/d − P, plus overall mean Z/d; interpretations ("challenges the model, not the inequality"; "full rule loses on average even if G > 0") | done |
| 7 | G2 constants and D28 noise summary pinned by SHA-256 with D21 provenance; substitution from development labels rejected | done |
| 8 | Drift screen [0.20, 0.47] before outcomes, applied to fresh blocks too; no recut | done |

The revision authorizes nothing. The inventory decision is unchanged in scope.

**Build (default layout, non-pass).** `latexmk -pdf -interaction=nonstopmode -halt-on-error` at `cbe40fb2` in a
separate worktree: exit 0, 47 pages, main text ends on page 8 (Impact Statement on page 9), 0 overfull boxes, 79
underfull, no undefined references or citations. Proposition C.6 and the decomposition render on page 23 as written.
The local PDF SHA-256 is `5490b9c3…`; it differs from the Writer's because PDFs embed timestamps.

**Text for the R1-PROOF-POLICY AI check to rate** (paper_B_manuscript `cbe40fb2665be3229102756238ab6a4f10ab7001`):
`sections/appendix.tex` lines 58–65 (statement of `prop:app-gap`), 67–85 (`app:offset`, "Dispersion and offset") and
239–245 (proof of `prop:app-gap`), read with their premises in `sections/theory.tex` lines 6–24 (definition of V and the
closed form of `prop:onestep`). If the optional edit is applied, the check should rate the revised commit instead.
This re-check is not that check, and it is not the coordinator spot check.
