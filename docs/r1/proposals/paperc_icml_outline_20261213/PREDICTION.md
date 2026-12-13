# Can noisy clues predict when to reverse a decision?

**Paper C Q2 · synthetic prediction protocol v2 · writer/20261213-22 · 13 December 2026**

A search has already paid to try an edit. Should it keep a slightly worse
model if doing so might open up better edits later? We will learn the
signed value of later search from noisy observations in training worlds.
Before seeing the outcomes in new worlds, we will choose a branch. Our
test asks whether those choices improve terminal gain over keeping only
immediate improvements, including when two mechanisms disagree.

**Design only.** All estimates and verdicts are pending. New derivations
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
with privileged information. The learner can only condition on cues. No maximization over future tapes.

## Roster and noisy observations

Use training magnitudes {1/2, 1} and test magnitudes {1/4, 3/4}. Within
each split, take all of the following profiles once per budget.

- One active channel, either direction and either magnitude gives 12.
- Two active channels, one favoring each branch, give 24. Choose an
  unordered pair, both orientations and the full two-by-two magnitude
  grid. Include equal strengths and all exact cancellations.
- Add one all-zero control on test only. Its noisy cues can induce losses.

Sort profiles lexicographically by signed $(t_I,t_L,t_X)$, then budgets
as listed. Use eight independent cue draws per profile and budget, indexed
0 through 7. A world consists of one such draw and its law. It contributes
all 17 margins with the same cues. This yields 1,152 training worlds and
1,184 test worlds (19,584 and 20,128 decisions). Split by law before
generating cues. A repeated public feature vector is legal. No signed
strength profile crosses the split.

For each channel generate four independent signs. Each is +1 with
probability $(1+3t_k/4)/2$, otherwise −1. The public cue $x_k$ is their
mean. A favorable mechanism can look unfavorable. An absent mechanism
can look active. Draws are independent of future tapes. These observations
are artificial clues, with reliability set by design.

**Commit once.** After design and code acceptance the coordinator generates
one 32-byte random seed per split, independently, and records their SHA-256
commitments in the launch manifest before any draw. Bind the seeds for
reviewed replay outside the learner. No selection, replacement or preview.
For each sign hash the ASCII string
`q2-v2|seedhex|split|profile|budget|draw|channel|sign` with SHA-256, using
the lowercase 64-digit seed hex, literal train or test, zero-based unsigned
decimal indices without padding (I,L,X in order) and no newline. Use +1
iff the first byte is strictly below 256 times its probability, always an
integer. Require distinct seeds and a unique key per sign. Fixtures use
separate seeds and miniature laws. No fixture may score the test roster.

## What the controller can learn

1. For training only, label each world once by the exact paired mean
   terminal difference at $m=0$ from the enumerator. This is $C$ because
   the continuation ignores $m$. Check against the formula. Expose only
   budget, three cues and this label to fitting. No held-out targets.
2. Fit a separate linear rule at each budget. Let $X$ have the three cue
   columns in I,L,X order, one row per training world, and $y$ the labels.
   Solve $(X^T X+I_3)\beta=X^T y$ in rational arithmetic. Give every world equal weight.
   Symmetry fixes the intercept at zero. No tuning, clipping or refitting.
   Save coefficients and digest. A budget-only constant fitted to the same
   labels is exactly zero by symmetry. Verify that it recovers immediate.
3. At test time pass **one record at a time** to a stateless function with
   frozen coefficients. Allow only $m,w,n,x_I,x_L,x_X$. Return
   $\widehat C=x^T\beta$ and $a=1[m+\widehat C>0]$. Keep only on strict
   improvement. Never pass active flags, directions, strengths, profile
   IDs, seeds, true effects, future draws, order or sibling records.
   An external wrapper associates predictions with keys. Commit the
   complete prediction file and digest before computing the test
   answer key or evaluating any test branch. Isolate predictor
   inputs from the generator, manifest secrets and scorer state.
4. Force both choices and use $Z=(a-1[m>0])(Y_K-Y_D)$ per paired atom.
   Average atoms exactly, then the 17 margins equally, then worlds
   equally within each reported group. Agreements contribute zero.
   Store losses. No filtering by apparent support or realized direction.

## Decision fixed before training

Pass only if **all three** mean gains over immediate are strictly positive
on test. Use all 1,184 worlds including the null control, the 384 single
channel worlds and the 768 opposing worlds as the three denominators.
Retain all budgets and zero-effect worlds within their assigned groups.
A zero in any group fails to show improvement there. A negative mean
shows harm there. Either fails the joint criterion. Report which condition
failed. Do not tune, resample or replace a failing group. A missing decision,
data leak, hash discrepancy or failed exact check is an engineering STOP,
with no scientific verdict.

The held-out signs and fitted coefficients are unknown. If the cues
cancel in training, the fitted rule can reproduce immediate everywhere
and fail on equality. Misleading test cues can trigger harmful switches.
These are finite benchmark comparisons conditional on the committed
draws. No population significance, unseen-task, real-world or whole-policy
claim follows. Even success leaves open whether usable clues exist in
real search histories.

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
- Describe variation across the eight cue replicates using the eight
  means by draw index for each criterion and their range. Keep all draws
  in the decision. Margins, atoms and shared tails are dependent. Treat
  none as independent samples for inference.

## Local handoff

Follow [§4](ORACLE.md) and add a train/test manifest, seed commitments,
fit table, locked recommendations, oracle key, paired traces, decision
and world summaries, ratio bins, harm tables and a machine-readable verdict.
Keep exact controls and predictions in distinct namespaces. For deterministic
checks use rational strings, sorted keys and SHA-256. Freeze test fixtures
for field leakage, secret or label substitution, split overlap, repeatability,
a zero coefficient vector, exact cancellation, a reversed cue, a bad switch,
a neutral switch and failure of just one of the three conditions.

Enumerate future gain once per profile and budget, since neither the noisy
cues nor the immediate margin enter the continuation. Join the gain to all
draws and margins by key, adding $m$ only on keep. The two splits together
require $73\times48\times(1+3+9+27)=140{,}160$ paired traces before reuse.
Check reuse against direct traversal on fixtures. Recompute summary totals
independently. Plan one Mac CPU process, no GPU or external inputs beyond
the approved seed pair and definitions. At 2 KiB per pair allow about
274 MiB for these traces. Estimate 1 GiB output and three CPU-hours for
both protocols together, subject to fixture measurement. Record actual
costs, hashes and all failed checks. No time-based scientific cutoff.

**Proposed decision for review.** Under R1-COORDINATOR-EXPERIMENT-AUTHORITY,
authorize only the reviewed, pinned local synthetic verification and one
committed training and test draw set. Require equality on controls before
prediction scoring and stop on any integrity failure. Report all three
criteria regardless of sign when the checks pass. No retry, real collection or downstream stage.
The coordinator must supply the actual pins, independent acceptance,
signature, published decision and execution card before any run.
