# When can later search reverse a keep decision?

**Paper C Q2 · proposed specification v2 · 13 December 2026 · writer/20261213-22**

Can a controller tell **before** choosing whether to give up a small
immediate gain for a better final model? The [digits study](README.md#why-the-digits-study-stopped)
produced no predicted discard group. Here we can calculate both outcomes
and deliberately vary what the controller knows about the future.
First check exact answers when the rule already knows which branch
has an advantage. Then [learn from noisy cues](PREDICTION.md) and ask
whether the learned rule improves terminal gain in unseen worlds.
Only the second question has an unknown answer.

[Plan §3](../../../../canon/PAPER_C_PLAN.md) steps 1–2 only. This is a
design for Local on Mac CPU. All new derivations below are **proof review
pending (R1-PROOF-POLICY)**. No new result, launch, data access, signed
change or extension of the earlier E-SYN authorization. Preserve its files.
The digits line stays closed. No fit, seed, observation or estimate from
digits enters a world. Q1 and the RL decision remain separate.

## 1. Price a run before giving credit to lookahead

**Fixed price.** Under no feedback (NF), keeping an edit does not alter
the distribution of future proposals or their increments. Under no
information (NI), today's actions and observations teach us nothing about
later gains. With additive gains, an exogenous stream and nonbinding caps,
the future term cancels. Charge a constant price per worker run. Execute
an optional edit only if its expected immediate reward after the best
legal keep decision exceeds the price. Discard, skip and pass on verification
at their respective ties. Compare the rule against full backward induction.

Reproduce the two fixed-price cases of the [exact E-SYN law](../../../../paperC/docs/PAPERC_E_SYN_VERIFICATION_VALUE_PROPOSAL_20261129.md)
in a separate implementation. Preserve all 32 equally weighted private
atoms, the three calls, four available runs, mandatory C (+1/4), optional
uninformative one-run verification, D (+1/8) and E (hidden fair ±1 with
a constant observation). Each proposal consumes a call even if skipped.
The [released checks](../../../../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
require identical actions on every atom. At 1/16, keep C, pass verification,
take and keep D, skip E. At 1/8, skip D too. Require priced objectives
1/4 and 1/8 respectively. Keep the existing +3/16 verification result
separate from any E2 effect.

**Hard caps.** Drop the fixed price. Before the next proposal let $w$ be
remaining worker runs and $n$ remaining manager calls. For this control
the next visible edit has known additive gain $v$ drawn independently and
uniformly from $\{-1,1,3\}/16$. A run reveals no new information. A
call is compulsory while both budgets remain. Skip spends the call.
Execution spends one additional run. A keep is free. Unused credits pay
zero. Put $r(v)=\max(0,v)$ and $V(0,n)=V(w,0)=0$. Then

$$
V(w,n)=E_v\max\{V(w,n-1),\ r(v)+V(w-1,n-1)\}.
$$

After seeing the proposal, price a run at
$\lambda(w,n)=V(w,n-1)-V(w-1,n-1)$. Both alternatives have paid
the current call. The strong horizon-one reference executes iff
$r(v)>\lambda(w,n)$ and keeps iff $v>0$. This accounts for a saved
run without crediting it with a change in proposal quality. Check all
$w=0,1,2,3$ and $n=0,1,2,3,4$ against a separate decision tree that
branches on each visible proposal, then the legal actions. Maximize
before observing the next proposal. Compare values, actions, charges
and residual budgets exactly, including states off the optimal path.

Sanity cases for the same +1/16 proposal with one run left give price
zero at one call and 1/12 at two calls. At two runs and two calls the
price returns to zero. A controller that always prices a run at zero
would miss the second case. This control uses gain units. The next
experiment uses bounded quality and changes a free keep choice after
the current worker charge, so neither branch pays that price twice.

## 2. Verify a single intervention under a common continuation

Fix an observed E2 state. The old model has true quality 1/2 and the
candidate has quality $1/2+m$. The current assessment and proposal are
already paid for. Both actions are legal even with no remaining credits.
Keep $K$ retains the candidate and discard $D$ retains the old model.
Set $a_m=1[m>0]$. The reference knows the exact immediate margin. An
error in it cannot create a switch here.

After either action the same continuation $\pi$ requests exactly one
proposal and runs it if both credits remain. Otherwise it stops without
spending either credit. When active, it spends one call and one run.
The measurement is constant. A visible edit identity and any signal
delivered in time determine its posterior mean gain. It keeps only for a
strictly positive posterior mean, with no further search. This fixed
execution rule isolates E2. Do not optimize the continuation separately
for the two branches. An independent scorer adds the **true** gain of a
kept follow-up, including negative gains, to retained quality.

### Finite roster and pre-action prediction

Cross the following axes exactly once. Use rational arithmetic throughout.

- Immediate margin $m=j/64$ for integers $j=-8,\ldots,8$.
- Remaining $(w,n)$ in $(0,0),(0,1),(1,0),(1,1)$. Write $b=1$ only for
  $(1,1)$, otherwise zero.
- Orientation $d=+1$ favors K and $d=-1$ favors D. Call that branch A
  and the other B. Carry both labels even in symmetric controls.
- Strength $s$ in $1/4,1/2,3/4,1$. Use $1/2,1$ for implementation
  fixtures. Use $1/4,3/4$ for the equality check. They are
  prespecified stress cases, with no claim of statistical independence.
- Seven rows in the next table. Use $g=1/4$. Each stratum has equal
  weight within its panel. Order rows as printed, then by increasing
  strength, orientation (−1 first), budget pair lexicographically and $j$. Never pool controls with active cases to
  improve apparent accuracy. Report duplicate control settings as such.

This gives 3,808 states, two forced branches each. For the verification panel
use only the three active rows, strengths 1/4 and 3/4, both orientations,
all margins and $(1,1)$, giving 204 states, 68 per channel. All other
states are mandatory diagnostic panels.

| Row | What changes between A and B | Expected advantage of A in later gain |
|---|---|---:|
| I · information | A gets an early signal, B the same signal after the last choice | $bgs/2$ |
| I-late | Both signals arrive after the choice | 0 |
| I-useless | Same timing as I, with accuracy 1/2 | 0 |
| L · ledger | A draws a useful proposal with probability $(1+s)/2$, B with probability $1/2$ | $bgs/2$ |
| L-common | Both use the exogenous probability $1/2$ | 0 |
| X · interaction | An exogenous useful edit adds $gs$ on A and zero on B | $bgs/2$ |
| X-common | The same edit adds $gs$ on both | 0 |

**I.** The sole proposal is exogenous, with gain $g\theta$ on either
model for a private fair sign $\theta$. A binary signal equals $\theta$
with probability $(1+s)/2$ except in I-useless. Conditional mean given
early sign $z$ is $gsz$ in I. With no useful signal it is zero. Only
delivery depends on the retained branch. The early positive sign occurs
half the time. This gives the first row without changing the edit.

**L.** Only the last ledger action changes the draw. A useful edit gains
$g$ on either model and a neutral one gains zero. Identity is visible
when proposed. The probability difference times $g$ gives the row.

**X.** A useful edit is proposed with probability 1/2 independently of the
ledger. The remaining probability gives a neutral edit. The proposal's
effect depends on which model it modifies. Identity and the applicable
gain are known at the follow-up. Neither L nor X has a signal.

For each state, pair a fair sign with a uniform integer $u=0,\ldots,7$,
giving 16 equally weighted atoms. Use the same atom for both branches.
For I set the signal correct iff $u<8p$ at its stated accuracy $p$.
For L and X draw the useful edit iff $u<8p$ at its stated probability.
Ignore the unused sign there. Keep all atoms, including ones with no
follow-up. This fixes the coupling, including the distribution of harms.
There are 60,928 pairs and 121,856 branch trajectories. These are exact
sums over a finite law. No fitted standard errors, seed bootstrap or
population extrapolation applies. Every terminal quality must lie in
$[0,1]$.

### Freeze the boundary before scoring

For active rows put $h=bgs/2$, otherwise zero. The predicted mathematical
boundary is $C^\pi=dh$, $q^\pi=m+dh$. Precompute an answer key by
formula separately from simulation. The exact action is $a_q=1[q^\pi>0]$.

- For $d=+1$, switch discard to keep exactly at $-h<m\le0$.
- For $d=-1$, switch keep to discard exactly at $0<m\le h$.
  At $m=h>0$ the action changes but its expected benefit is zero.
- Count strict sign reversals ($mq^\pi<0$), immediate ties, terminal ties
  and changed actions separately. No action changes at $h=0$.

**Analytic benchmark.** Give the predictor only $m,w,n$, the public direction
$d$ and the binary flag that a channel is active. Set the flag to one
for I, L and X, zero for all four controls. This gives both rules the
direction and presence of an advantage by construction. Fix nominal strength at
1/2 regardless of the actual strength. Predict keep iff
$m+d\,b\,1[\mathrm{active}]/16>0$. This coarse rule can overreact to
a weak channel and miss a strong one. Its inputs describe deliberately
favorable information. It tests sensitivity to an inaccurate magnitude,
and cannot establish that a learner discovers a mechanism. Neither the immediate nor
the coarse rule sees the strength, state ID, atom, future proposal,
signal, branch score or answer key. Both have access to the same public
inputs. The common continuation may use the stated world law for its
posterior only **after** the intervention. Each strength defines a
separate world. The oracle conditions on that world's law. Do not mix
strengths to compute a posterior over worlds.

## 3. Exact checks and loss accounting

For atom $i$ let $D_i=Y_{Ki}-Y_{Di}$ using terminal qualities. Compute
$q$ as the exact average of $D_i$, then $C=q-m$. Check both independently
against the key. For predictor $a$ and comparator $c$, compute realized
$Z_i(c)=(a-c)D_i$. Its mean within a state is $(a-c)q$. Compare to
$a_m$, always keep, always discard and $a_q$. Present the exact maximum
gain over immediate, $(a_q-a_m)q$, beside the coarse forecast's gain.
A choice that agrees scores zero even when the branches differ.

| Output | Fixed definition |
|---|---|
| Margin map | One row per state with both terminal expectations, $m,C,q$, all actions, predicted and optimal switch direction, both tie flags and budgets |
| Missed opportunity | $a=a_m\ne a_q$ and nonzero $q$. Count and sum lost $\lvert q\rvert$ per assigned state |
| Harmful switch | $a\ne a_m$ and $(a-a_m)q<0$. Count and sum the magnitude per assigned state |
| Useful and neutral switches | Same change with positive and zero expected gain, respectively. Show both directions, agreements and conditional means. Empty groups have no mean |
| Realized value | Full atom distribution of signed payoffs including losses, zeros and gains, means by state and panel, branch calls and runs. An unlucky atom can occur on a beneficial switch |
| Regret | Mean $(a_q-a)q$. Require equality to missed plus harmful loss, including zero-cost ties |

**Engineering acceptance.** Require exact equality on §1, all roster and
atom counts, unit total probability per state, the boundary on every
state, legal actions, budgets, identities and zero continuation advantage
in every control and exhausted state. Changing hidden inputs alone must
leave the saved recommendation byte-identical. Independently recompute
all summaries from traces. Require deterministic hashes on fixture replay.
An unexplained mismatch, leaked field, missing pair or duplicate key stops
the affected check. Preserve the discrepancy and report it. No silent
repair, selective exclusion or empirical tolerance.

### Freeze the exact answers

Require exact equality to the [independent derivation](https://github.com/dowlingwong/Agent_paper_B/blob/df47794efbe26d38de1a7b003df6142907a0e82e/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
and the counts below. Each row covers 17 margins **within one channel**.
The signed sum is over state means against immediate, including agreements.

| Strength | Direction | Useful | Neutral | Harmful | Missed | Signed sum |
|---|---:|---:|---:|---:|---:|---:|
| 1/4 | −1 | 1 | 1 | 2 | 0 | −1/32 |
| 1/4 | +1 | 2 | 1 | 1 | 0 | +1/32 |
| 3/4 | −1 | 4 | 0 | 0 | 1 | +7/32 |
| 3/4 | +1 | 4 | 0 | 0 | 2 | +9/32 |

For each of I, L and X require 16 switches, 52 agreements, three harmful
switches and three misses. Require mean gain **0** over the 34 weak states,
**1/68** over the 34 strong states and **1/136** over all 68. These are
identities of the design. Disagreement signals a defect. Reproduction
cannot establish predictive skill.

The strict keep rule discards both immediate and terminal ties. At nominal
magnitude 4/64 the positive orientation switches at indices −3 through 0.
The negative orientation switches at 1 through 4. One includes the immediate
tie and the other includes the far boundary. This explains the unequal sums.
At strength 1/4 the forecast doubles the true magnitude and the gains and
losses cancel.

For each nonzero channel effect, replace the forecast by the true signed
effect times each of 0, 1/2, 2/3, 1, 3/2, 2 and 3. Plot mean gain, harmful
and missed counts and losses against this ratio, by channel and strength.
Keep the nominal rule visible. Check zero regret at ratio one and zero
switches at zero. Tabulate the complete signed atom histogram, probability
of loss, unconditional negative contribution and worst loss by channel,
strength and direction, both overall and on switches. Report empty subsets.
I can retain a harmful follow-up. L and X have nonnegative follow-up gains
but changing the immediate choice can still hurt. Equal means need not
imply equal risk. Keep zero-effect controls outside ratio calculations.

## 4. Local implementation and review

1. On a new branch implement isolated modules under `paperC/src/paperc/esyn/`
   with standard-library Python 3.11, `Fraction` and stable integer keys.
   Use separate functions for pricing, legal history, prediction, forced
   continuation, private scoring and independent checks. For the exact controls,
   use only this design and the cited synthetic definitions.
2. Before any full run, pin both specifications by hash, including the
   [prediction protocol](PREDICTION.md), plus code, tests,
   interpreter, exact command, ordered roster, metrics and criteria.
   Require independent design and launch review, the coordinator's
   published approval and a separate card. These local synthetic checks stay
   outside batch dispatch. No automatic retry or subsequent stage.
3. In a new output directory write a manifest and §1 verification.
   Stop on failure. Build a public input projection, lock predictions
   and their digest, then generate a separate formula key before scoring.
   The controller receives only its projection. Pair by immutable keys
   outside the controller. Never join the private key into policy inputs.
4. Enumerate both branches per atom. Emit `prices.json`, `predictions.jsonl`,
   `key.jsonl`, `pairs.jsonl`, `states.csv`, `panels.csv`, `checks.json`
   and `SHA256SUMS` plus the manifest. Use reduced numerator/denominator
   strings, sorted keys, UTF-8 and LF. Store charges, observation timing,
   chosen follow-up, private truth and both final qualities in the scorer
   trace. Keep host metadata and timestamps outside deterministic hashes.
5. Tests must catch a call charged only on execute, swapped budgets, a
   peek at a late signal, leaked strength or IDs, branch-dependent draws
   in X, changed interaction in L, reversed sign, ties kept, missing and
   duplicate atoms, ignored losses and an altered output digest. Include
   zero budgets, exact boundaries and negative realized gains. Supply
   focused tests, matched base/tip suites and independent code review.
6. Plan for one Mac CPU process, no GPU, model, network or real data.
   Stream paired rows and keep only per-state totals in memory. For §§1–3 alone, at 2 KiB
   per pair the paired trace would occupy about 119 MiB. Allow 256 MiB for
   output and estimate one CPU-hour for planning, pending a fixture
   benchmark. Report actual CPU, wall time, peak memory, bytes, IDs and
   hashes separately. No elapsed time determines a result.

Local hands the coordinator the review, pins, checks and all panels,
including failed criteria. Writer can plot the exact map only after a
reviewed release. No new empirical number belongs in the outline yet.
