# Paper C · When does looking ahead change the best first move?

16 December 2026 · writer/20261216-01 · v1.1 · **Unsigned Tier E draft. No run or read authorized.**

[PLAN §10](../PLAN.md#10-open-decisions) R1-BC-DACBENCH and [§4E](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#e-dacbench-controls-and-transfer) govern.
Incorporate [definitions v1.1](DACBENCH_DEFINITIONS_20261215.md) at `11c9cdf358bc1b473719d299a9403b77427c143d`
(SHA-256 `312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`).
Use Local’s [exact kernel](https://github.com/dowlingwong/Agent_paper_B/blob/68942868f60342c8cf7c5485c64031e7eedd6260/r1/c3/dacbench.py)
at `68942868f60342c8cf7c5485c64031e7eedd6260`, SHA-256
`1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0`.

## Matched bit strings

LeadingOnes (LO) counts initial ones. OneMax (OM) counts all ones. Give each rule the objective,
length $n$, score $i$, ordered radii $A$, remaining mutations $h$ and the same model.
Hide bits, masks, seeds and optimal labels. Start from fair bits. Charge initialization separately.
Choose $A[a]$ by zero-based index, flip that many distinct uniform bits, retain nonworse strings
and observe only the new score. Spend one mutation even on rejection. Absorb at $n$.
No offer, price or skip. Use `transition`, `initial_score_distribution` and `solve` exactly.

| Split | Length and radii | Horizons and amount |
|---|---|---|
| Development | 10,20 with 1 through $n$, then 50 with (1,2,4,8,16) | 2,3,5,10,20,40 for constant tuning. Fit once per refit across horizons. |
| Evaluation | (14,22) × (full, (1,2,5,9)) | × (4,7,12). Keep each entire table together. 12 configurations, 512 common replay starts each. |

For each objective fit 32 learned greedy rules, 512 independent mutations per development
$(n,i,r)$ with $i<n$ and legal radius. That gives 750 cells and 12,288,000 examples per
objective across refits. Fit retained increment on all monomials through degree three in $(1/n,i/n,r/n)$.
Use the v1.1 binary64 DGELSD recipe (one thread, cutoff $10^{-14}$, ridge $10^{-6}$ on
nonconstant terms in mean squared loss). Log ranks and spectral conditions before and after
augmentation. Three distinct lengths make the cubic in $1/n$ dependent by construction.
Record infinite condition for deficient rank. Require full rank after ridge.
Clip to $[0,n-i]$, then round once to 12 places, nearest ties to even. Compare rationally.
Keep every exact tie, deploying the smallest tied radius or rate throughout.

Use UTF-8 `dac-v11/C/horizon/split/cell/root/repeat/stream/step`.
Mask the first eight SHA-256 bytes big-endian to 63 bits. Use unpadded zero-based
indices, zero for unused fields, rightmost cell index fastest, roots 0–511 within cell,
fit repeats 0–31. Use split `interval`, stream `bootstrap`, step 0–9999 for one paired
draw vector per resample. Pin CPython 3.14.5 Random per key with integer seed, randrange
for bounded draws, forward Fisher–Yates for permutations.
For `fit` number cells by LO then OM, ascending length, score and radius. Use `string`
(fair LO suffix or uniform OM subset of $i$ positions) and `mask` streams. For `evaluation` number cells by
$(n,A,H)$ in table order. Draw fair bits with bound two. Use `bits` for initialization and `permutation` at each step,
taking the first $r$ positions. Omit policy and objective from replay keys to pair starts and draws.

## Freeze both controls together

Publish a prediction-only commit before **anyone** computes a validation map.
Record its full SHA and SHA-256 of each file in a reviewed manifest supplement with grid, weights,
code, fit digests and rules. The coordinator verifies publication and order. Dispatch scoring only
within the exact Science Review decision after explicit clearance. The scoring commit must descend from the freeze and verify every byte before
use. Record both SHAs, receipt times and first computation. No validation fixtures.
Commit `horizon.json` with both OM aggregate forecasts below, the deployment prediction,
LO invariant, tuned constants, frozen regressors and policy rules. Archive raw predictions
at scoring. **No held-out bit-string labels, including one- or two-step OM labels**, solutions, visits or outcomes before the freeze.
Only ToySGD may use the short formulas below to commit `momentum.json` with predicted
first sets, boundaries and reversal flags at all sampled momenta and throughout $[0,1]$.
Keep each complete momentum curve and its discrete cells together.
No length-3 or length-5 validation trajectories before clearance.

## Three distinct readings of horizon

1. **Forced states.** Use $V_0(i)=i$, $Q_h(i,r)=E[V_{h-1}(j)\mid i,r]$ and $V_h=\max_r Q_h$.
   Save all values and maximizing sets. Count disjoint one-step and $h$-step sets over
   $nH$ pairs ($i<n$, $h=1,\ldots,H$), including ties. Average six fractions equally per
   family. OM passes only with at least one full-grid conflict **and** a strictly lower
   restricted mean fraction. Report both tests. LO requires every greedy choice to stay optimal
   with zero regret. Violation stops qualification.
2. **Deployment.** Propagate exact start mass under each policy at every step. Compare rolling
   $\min(2,h)$ planning with exact greedy, both using the same model. OM passes independently
   iff mean terminal score difference (planner minus greedy, 12 equal weights) is positive.
   LO must give zero. A zero or negative OM mean fails this prediction.
   Report score, gain over start, visitation including absorption,
   probability of ever meeting a conflict and regret $V_h-Q_h$ per decision and per start.
   Require summed expected regrets to equal the optimal terminal score gap. Keep uncapped time
   and native rewards separate.
3. **Descriptive controls.** Include full dynamic programming, learned greedy and the best fixed radius among
   1 and 2 per objective by exact mean gain on the 18 equally weighted development settings.
   Report learned minus exact greedy separately per objective over 12 equal weights.

For each learned contrast publish all 32 exact refit values, mean, sample SD and conditional
95% interval. Resample 32 whole refits with replacement 10,000 times, preserving pairings
and weights. Take sorted means 250 and 9,750 (one-based). This measures training variation
on this grid. Replay checks paths independently under identical draws and supplies no evidence interval.
No sampling intervals for deterministic predictions.

Check Bellman identities and known answers before use. At full $(10,4,2)$ OM greedy 10 gives
$32/5$ versus $488/75$ for 8 under optimal continuation, gap $8/75$. Require no LO reversal.
At full length 20 and ten steps require OM conflicts only at 8–11 inclusive and none on LO.
At length 50 require none on either objective at all six listed horizons.

## Modified ToySGD · Can two steps predict a later reversal?

Replace the default polynomial, zero-gradient reset, log actions and reward with
$f=cx^2/2$, $(x,v)=(1,0)$, true gradient $cx$, raw rates and terminal loss.
Observe $(x,v,c,\beta,A,h)$. Spend one update per rate, $v'=\beta v+\alpha cx$,
$x'=x-v'$. Keep $c$ fixed across momentum comparisons. At $c=1$, rates (1/4,3/4)
and two updates verify all four sequences, the switch from 3/4 to 1/4 with tie at 3/8,
and best losses 0.034453125 and 0.000703125 respectively at momentum 3/5.

Cross $c=(3/4,5/4)$, lists ((1/5,4/5),(1/6,1/2,5/6)), momentum (1/7,2/7,4/7,6/7)
and $H=(3,5)$. No seeds. Predict reversal iff greedy and two-step minimizing first sets
are disjoint. Use $x_1=1-c\alpha_1$ and $x_2=x_1(1-c\alpha_2)-\beta c\alpha_1$.
After clearance enumerate all $|A|^H$ sequences per cell and independently check each
prefix recursively. True reversals require disjoint greedy and horizon-optimal first sets. Across all 32
equal cells pass only for fewer errors than always predicting no reversal. Report misses,
false alarms and regret per first rate with optimal continuation. Also compare deployed
greedy, rolling two-step, optimum and a constant per list tuned for minimum mean loss at
$c=1,H=2$, momenta (1/10,3/8,3/5).

For all eight $(c,A,H)$ curves use v1.1 exact Sturm isolation on pairwise terminal-loss
differences. Merge equal roots, retain identical curves, test endpoints, each root and
one rational interior per interval. Report all changes of minimizing first sets including
isolated ties, exact matches, misses and extras. No sampling interval or network claim.

**Outside this stage.** For later SGD-DL review propose win/tie/loss counts by prefix
from the sign of immediate minus lookahead scored loss, including agreements and failed
branches. Keep the 20-nat primary and all pairs. No SGD-DL, digits reopening, Q1 or Q3 here.

## Admission and custody

Local must qualify the actual step and mask sampler by exhaustive injection and bounded draws
at lengths 6 and 8 under v1.1, including both objectives, initial laws, ties, budget, absorption,
index mapping and replay. The seeded fixture helper alone cannot qualify the adapter.
For checks before the freeze use development fixtures only. Before fitting, pin the driver, solver build, PRNG, commands, seed ledger,
tests, host, memory and storage in the signed stage manifest. Check both paper registries,
protected assignments and B D.3 for collisions including narrowed seeds. Reject unintended reuse.

Under [R1-SCIENTIFIC-AUTHORITY](../../../canon/SCIENTIFIC_AUTHORITY.md), route Paper C
alone through Design and independent Science Review as a `stage` case. No pooled test or
multiplicity claim. Require unconditional Science Review ACCEPT on this exact note, proposal,
budget and launch pins. Keep separate engineering reviews, the PLAN row and strict checks.
The coordinator verifies the current decision ID and dispatches only within its bounds.
Missing inputs, changed pins or a checker requiring the old signer block execution.
Compute uses one serial CPU lane, zero GPU or model calls. Apply [batch safeguards](../runbooks/BATCH_EXECUTION.md)
to eligible work. Reconcile IDs, intents, leases and charges before dispatch. Reserve peak
writes plus outstanding reservations and 5 GiB free. No automatic scoring, retry or release.

Seal raw inputs, fits, decisions, exact tables, replay and checks outside Git at
`<approved-private-root>/dacbench_c_cpu_v1/<manifest-sha256>/attempt-01/`
with exclusive creation, restricted access, immutable SHA256SUMS and terminal receipt.
Record manifest, seal digest, coverage by unit and child, failures, actual CPU, memory,
storage and authorized report under `docs/r1/reports/dacbench_c_cpu_v1/`.
Expose only permitted metadata. Each protected read or release requires its own Science Review
approval and PLAN row. Preserve single-use and hash-only rules. Send released results to
Science Review for interpretation and a separate support verdict. Cite that decision ID.

**STOP.** On failed checks, prior exposure, uncertain ordering, leakage, drift, interference, unknown job,
missing pair or receipt, invalid arithmetic or resource shortfall, freeze, preserve and alert
the coordinator. Escalate validity STOPs to the author. Treat exposed cases as development only pending review.
Infrastructure loss gets no score. Never replace or impute. Withhold affected
comparisons. Keep valid adverse results, ties and empty units with reasons. A failed scientific
prediction is scored as declared and never retried.

**Pending** review records, signed pins, absolute seal path, prediction receipt and scoring clearance.
