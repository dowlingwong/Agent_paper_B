# Can noisy clues predict when to reverse a decision?

**Paper C Q2 · synthetic prediction protocol v3 · writer/20261213-23 · 13 December 2026**

A search has already paid to try an edit. Should it keep a slightly worse
model if doing so might open up better edits later? We will learn the
signed value of later search from noisy observations in training worlds.
Before seeing the outcomes in new worlds, we will choose a branch. Our
test asks whether those choices improve terminal gain over keeping only
immediate improvements, including when two mechanisms disagree.

We predict a gain when one mechanism acts and a small loss when two
pull in opposite directions. A positive overall mean could hide that loss.
We will average over every possible test observation and measure how much
the answer varies when the rule learns from different training samples.

**Design only.** All finite-training results and verdicts are pending. New derivations
await proof review under R1-PROOF-POLICY. This supplements the
[exact controls](ORACLE.md) under PLAN §10 13 Dec (h). It grants no
execution, real forks, sizing or transfer claim. The digits STOP stands.
No digits input enters this design. Q1 deployment and Q3 remain separate.

## A world and the value of a saved run

Use additive gain units with starting value zero. There is no clipping.
The intervention is free. Keeping adds the known margin $m$, discarding
adds zero. Both start with the same remaining runs $w$ and calls $n$.
Use $(1,1),(2,2),(2,3),(2,4)$ and $m=j/192$ for integers −8 through 8.
A finer grid resolves small effects when several channels compete.

One special proposal comes first. Choose I, L or X uniformly, independently
of the branch. Only the chosen channel acts. A world specifies a signed
strength $t_k$ for each channel. Its sign favors keep (+) or discard (−),
with magnitude $s_k=|t_k|$. Use the [§2 laws and paired atoms](ORACLE.md)
at that magnitude for active channels. At zero use I-late (fair uninformative
sign), L-common or X-common with zero gain, respectively. All other calls
draw the independent visible edits of §1. A mixture lets two opposing
mechanisms influence the same decision without charging two special runs.

**Common continuation.** Both branches pay one call to see the special
proposal. Here the early I signal arrives **before execution**. The late
one arrives after every decision. On the favored branch I has posterior
mean $g s_I z$ for early sign $z$, otherwise zero. L and X reveal their
gain by identity and retained model as in §2. Use $g=1/4$. The continuation
knows the law at this point. It executes only if the positive part of the
posterior mean exceeds the [§1 price](ORACLE.md) $\lambda(w,n)$. If run,
keep only on a strictly positive posterior mean. Charge one run and add
the realized gain on a keep. There is no extra information at measurement.
For all remaining calls use the §1 dynamic program (DP) with the actual
remaining budgets. Stop when either reaches zero. The same continuation
code applies on both branches. The pre-action learner never sees the hidden
profile or the special draw.

**Scorer's key.** Skipping leaves $V(w,n-1)$. Executing sacrifices
$\lambda$ of future value. With $[x]_+=\max(x,0)$ the expected excess
over skipping is the positive part of the posterior mean less the price,
floored at zero. Thus the favored branch's advantage within channel is

$$
h_I=[g s_I-\lambda]_+/2,\qquad
h_L=s_L[g-\lambda]_+/2,\qquad
h_X=[g s_X-\lambda]_+/2.
$$

I has a positive signal half the time, L changes the probability of a
profitable draw, and X changes the return on half the draws. Inactive
channels contribute zero. Require exact agreement with
$C=\sum_k \operatorname{sign}(t_k)h_k/3$ and $q=m+C$.
Use sign zero at zero. For the four budgets in order the prices are
0, 0, 7/144 and 11/144. At strength 1/4 an I or X opportunity clears
the third price but fails the fourth. L still changes the chance of a
profitable run. Show each contribution, including cancellation, and
the switch region for every budget. Compare the first two as an equal-price
control even though their terminal levels differ.

**Independent check.** Enumerate one channel, one of the 16 paired atoms
and a common tape of $n-1$ ordinary proposals indexed by future call.
All $48\cdot3^{n-1}$ possibilities have equal weight. Retain unused suffixes
with zero charges for unused calls. Validate both branches, even if they exhaust credits at
different times. Compare expected values with a second backward induction
over observable histories, integrating hidden signs before maximizing.
Check the formula above separately.
The oracle conditions on the full law. Its advantage measures headroom
with privileged information. The learner sees only the margin, budgets and clues.
Neither rule can choose after seeing future draws.

## Roster and noisy observations

Use training magnitudes {1/2, 1} and test magnitudes {1/4, 3/4}. Within
each split, take all of the following profiles once per budget.

- One active channel, either direction and either magnitude gives 12.
- Two active channels, one favoring each branch, give 24. Choose an
  unordered pair, both orientations and the full two-by-two magnitude
  grid. Include equal strengths and all exact cancellations.
- Add one all-zero control on test only. Its noisy cues can induce losses.

Sort profiles lexicographically by signed $(t_I,t_L,t_X)$, then budgets
as listed. Split by law before generating cues. A repeated public feature
vector is legal. No signed strength profile crosses the split.

For each channel take the mean $x_k$ of four independent signs. Each sign
is +1 with probability $p_k=(1+3t_k/4)/2$, otherwise −1. A favorable
mechanism can look unfavorable. An absent mechanism can look active.
Channels are independent given the profile and independent of future tapes.
These are artificial clues with reliability set by design.

### Training samples

Use all 32 independent 32-byte seeds in [training-seeds-v3.txt](training-seeds-v3.txt)
in file order. Each line is one lowercase hexadecimal seed followed by LF.
Pin the file in the launch manifest by SHA-256
`0f8f25b2adcbcec586b8a1c5623ded4b371df594939350e8ad07ad8949cd0e75`.
The seeds were drawn once from the system random source before fitting.
Reject a wrong digest, missing, duplicate, malformed or reordered seed.
No selection, replacement, preview or extra replicates.

Each seed defines one complete training sample. Draw eight cue vectors per
profile and budget, giving $36\times4\times8=1{,}152$ training rows per
sample. Use the same cues for every margin. Fit once per budget on its
288 rows. Across 32 samples this gives 36,864 rows and 128 fits.

For each sign hash the ASCII string
`q2-v3|seedhex|train|profile|budget|draw|channel|sign` with SHA-256.
Insert the 64 hex digits and zero-based decimal indices without padding
or newline. Use sorted training profile (0–35), budget (0–3), draw (0–7),
channel (I,L,X in order) and sign (0–3). Keep the literal `train`.
Use +1 iff the first byte is strictly below $256p_k=128+96t_k$.
Require unique keys. Fixtures use disjoint seeds and miniature laws.

### Test distribution

There is no test seed. For each of the 37 profiles and four budgets use
all 125 triples $r=(r_I,r_L,r_X)$ in lexicographic order, with each count
of positive signs running from 0 to 4. Set $x_k=r_k/2-1$. The scorer
assigns the probability

$$
P_t(r)=\prod_{k\in\{I,L,X\}} {4\choose r_k}p_k^{r_k}(1-p_k)^{4-r_k}.
$$

Require 125 distinct triples with positive rational weights summing to
one per profile and budget. Equal weights on the triples would change
the test. Use all 17 margins for each triple. Each fitted set of rules
therefore covers 18,500 weighted cue rows and 314,500 decisions.

## What the controller can learn

1. Label each training row once by the exact paired mean
   terminal difference at $m=0$ from the enumerator. This is $C$ because
   the continuation ignores $m$. Check against the formula. Expose only
   budget, three cues and this label to fitting. No held-out targets.
2. Fit separately for each seed and budget. Let $X$ have the three cue
   columns in I,L,X order, one row per cue draw, and $y$ the labels.
   Solve $(X^T X+I_3)\beta=X^T y$ in rational arithmetic. Weight the rows equally.
   The unit penalty guarantees invertibility.
   Symmetry fixes the intercept at zero. No tuning, clipping or refitting.
   Save each coefficient vector and its digest. A budget-only constant fitted to the same
   labels is exactly zero by symmetry. Verify that it recovers immediate.
3. At test time pass **one record at a time** to a stateless function with
   frozen coefficients. Allow only $m,w,n,x_I,x_L,x_X$. Return
   $\widehat C=x^T\beta$ and $a=1[m+\widehat C>0]$. Keep only on strict
   improvement. Never pass active flags, directions, strengths, profile
   IDs, seeds, weights, true effects, future draws, order or sibling records.
   An external wrapper associates predictions with keys. Commit the
   predictions for all 32 samples and their digest before computing
   the test answer key or evaluating any test branch. Isolate the
   predictor from the generator, seed file and scorer state.
4. Force both choices and use $Z=(a-1[m>0])(Y_K-Y_D)$ per paired atom.
   Average atoms exactly. The resulting payoff is
   $(a-1[m>0])(m+C)$. Retain losses. Agreements contribute zero.

## Prediction and decision fixed before training

The [independent v2 review](https://github.com/dowlingwong/Agent_paper_B/blob/89124d6aadd8d99b0059eda4856824aca65439dc/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
found a positive opposing-group mean in 46.8% of its 400 simulations
with sampled test cues. We use its **population calculation** below as
our advance prediction. It replaces the training cross-products by their
expectations at the same sample size, retains the unit penalty and averages
over the test cue law. These rounded values are benchmarks. The expectation
of a fitted decision need not equal the decision at expected moments.

| Group | Profiles | Profile and budget pairs | Predicted gain over immediate |
|---|---:|---:|---:|
| All, including null | 37 | 148 | +0.000129 |
| Single channel | 12 | 48 | +0.000457 |
| Opposing channels | 24 | 96 | −0.000010 |
| Null control | 1 | 4 | −0.000478 |

When no channel acts, the immediate choice is already optimal. Noise can
only lose value or leave it unchanged. With opposing channels, the true
advantages can nearly cancel while noisy cues still provoke switches.
We predict that the rule will fail the joint improvement criterion.
The fitted rules can contradict that prediction.

For each training seed $i$ and group $G$, compute one gain $D_{iG}$.
Within each profile and budget take the exact expectation over cues with
$P_t(r)$ and the uniform mean over margins. Average the four budgets and
the profiles in $G$ equally. Keep all ties and cancellations. Verify
$37D_{i,all}=12D_{i,single}+24D_{i,opposing}+D_{i,null}$ for every seed.

For each group take the arithmetic mean $d$ of its 32 gains and their
sample variance $s^2$ with divisor 31. Use the two-sided approximate
95% Student interval $[d-2.04s/\sqrt{32},d+2.04s/\sqrt{32}]$ (31 degrees
of freedom, multiplier fixed at 2.04). It describes training variation
under this simulator. Intervals are marginal and share the same training
samples. They provide no simultaneous coverage or inference across tasks.

- **Improvement** if the lower endpoint exceeds zero.
- **Harm** if the upper endpoint is below zero.
- **No improvement established** if the interval contains zero, including
  either boundary. This leaves the sign unresolved and cannot show equivalence.

For an exact decision compare $32d^2$ with $(51/25)^2s^2$ using fractions.
Only strict excess resolves the sign, given by $d$. This also handles zero
variance. Round only for display. **Joint pass requires improvement in
all three groups** (all, single and opposing). Report the null decision
separately. A failure in any required group fails the joint test even
when the overall interval is positive. Report which group and why.
Compare all four means with the predictions and give signed differences.
Use only the intervals for the verdict, even if a prediction is wrong.

No tuning, resampling, replacement or second test. Missing data, a leak,
a pin mismatch or failed integrity check is an engineering STOP with no
scientific verdict. A valid adverse outcome stays in the record. Even a
joint pass would concern one decision with artificial clues under this
continuation. It would leave real histories and whole policies untested.

### Required readout

- Show all three means, the null group and each budget, channel or pair,
  magnitude pair and orientation. Include always keep, always discard,
  the immediate rule and the exact law-aware oracle. Report the full
  [loss accounting](ORACLE.md) with both tie types and the regret identity.
  Keep losses on null and cancelling profiles visible.
- Tabulate sign errors and $|\widehat C|/|C|$ in bins [0,1/2), [1/2,1),
  {1}, (1,2), {2}, (2,infinity), split by correct, zero or reversed
  direction. Give $C=0$ its own panel. Include counts, mean gain, harmful
  switches and misses with loss per decision. Preserve empty bins.
- For each special channel show the signed atom histogram, probability,
  mean contribution and worst loss below zero, overall and conditional
  on switching. Also report total gain by world profile. A channel can
  hurt on its own while another offsets the loss in expectation.
- Publish all 32 gains per group in seed order, their mean, standard
  deviation, range, counts by sign, interval and verdict. For every
  breakdown show raw counts and probability mass. Use the same weights
  as for the gain and normalize conditional means by their included mass.
  Empty cells have no mean. Margins, cues, profiles and paired atoms
  provide no extra independent replicates.

## Local handoff

Follow [§4](ORACLE.md) and add a train/test manifest, seed commitments,
fit table, locked recommendations, oracle key, paired traces, decision
and world summaries, ratio bins, harm tables and a machine-readable verdict.
Keep exact controls and predictions in distinct namespaces. For deterministic
checks use rational strings, sorted keys and SHA-256. Store the exact
mean and squared half-width so readers can recover each interval.
Freeze test fixtures for field leakage, seed or label substitution, split overlap, repeatability,
a zero coefficient vector, exact cancellation, a reversed cue, a bad switch,
a neutral switch and failure of just one of the three conditions. Reject
uniform cue weights even if they sum to one. Check against direct sign
enumeration on fixtures. Test both endpoint ties, zero variance at each
sign, the group identity and a missing seed. Never use production draws
or score the full roster in a fixture.

Lock the 272,000 distinct recommendations keyed by training replicate,
budget, cue triple and margin before scoring. The scorer joins them to
all 37 profiles with their own weights, yielding 10,064,000 decisions.
Enumerate future gain once per profile and budget. Add $m$ only on keep.
Both splits together need $73\times48\times(1+3+9+27)=140{,}160$
paired traces. Check reuse against direct traversal on fixtures. Aggregate
atom histograms from cached differences by switch direction and margin.
Recompute summary totals independently.

Plan one Mac CPU process, no GPU, network or real data. At 2 KiB per pair
allow about 274 MiB for traces and at 512 bytes per locked prediction about
133 MiB for predictions. Stream joins and retain compact summaries. Estimate
2 GiB and six CPU-hours for prediction alone. Validate these
estimates on fixtures before authorization. Record actual costs, hashes and
all failed checks. No time-based scientific cutoff.

**Proposed decision for review.** Under R1-COORDINATOR-EXPERIMENT-AUTHORITY,
authorize only the reviewed, pinned local synthetic prediction study with
the committed seeds and exact test distribution. Require equality on the
accepted controls before scoring. Stop on any integrity failure. Report
every group regardless of sign. No retry, real collection or downstream
stage. The exact study has its own card. Prediction requires independent
design and launch acceptance, code and manifest pins, coordinator signature,
published decision and a separate execution card.
