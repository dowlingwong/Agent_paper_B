# Paper B · When does seeing the offered radius pay?

16 December 2026 · writer/20261216-01 · v1.1 · **Unsigned Tier E draft. No run or read authorized.**

[PLAN §10](../PLAN.md#10-open-decisions) R1-BC-DACBENCH and [§4E](../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#e-dacbench-controls-and-transfer) govern.
Incorporate [definitions v1.1](DACBENCH_DEFINITIONS_20261215.md) at `11c9cdf358bc1b473719d299a9403b77427c143d`
(SHA-256 `312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`).
Use Local’s [exact kernel](https://github.com/dowlingwong/Agent_paper_B/blob/68942868f60342c8cf7c5485c64031e7eedd6260/r1/c3/dacbench.py)
at `68942868f60342c8cf7c5485c64031e7eedd6260`, SHA-256
`1db6619f706601057430551d94af7626669d1c526867b42e50ba61d596bedbb0`.

## One offer, one decision

LeadingOnes counts initial ones. At score $i<n$ start with $i$ ones, a zero and a fresh fair
suffix. Offer either radius in $A$ with probability 1/2 each. Both arms know $n,i,A$, law,
one remaining move and price $g$. Only the informed arm sees the draw $r$. Hide bits, mask,
seed and candidate. Execute once iff forecast exceeds $g$, else skip for zero. Flip $r$
distinct uniform bits, reveal the candidate score after execution and retain a nonworse
candidate. Charge initialization separately. Unused budget expires.

After clearance the scorer keeps the same potential increment $\Delta$ even on a double skip.
By the exact kernel $u_r=2(1-2^{-(n-i)})\binom{n-i-1}{r-1}/\binom nr$.
Let $m$ be its offer mean. Check `paper_b_screen` against direct net rewards,
$D(g)=E[(u_r-g)_+]-(m-g)_+$. At $(50,4,(1,8))$ require gains near 0.04000 and 0.16905
and $D$ within $10^{-5}$ of 0, 0.030 and 0 at prices 0.02, 0.10 and 0.20.
At 0.02 both execute. At 0.10 only the informed arm rejects 1. At 0.20 both skip. Check ties at both gains and the mean.
These are known development checks.

## Roster and freeze

| Split | Lengths × lists × all scores below $n$ | Budget |
|---|---|---|
| fit | (10,20,50) × ((1,4),(1,8)) × ascending $i$ | 160 cells × 512 offers × 32 refits = 2,621,440 |
| evaluation | (16,32) × ((1,3),(2,7)) × ascending $i$ | 96 exact cells plus 49,152 replay offers |

Use UTF-8 `dac-v11/B/screen/split/cell/root/repeat/stream/step`.
Mask the first eight SHA-256 bytes big-endian to 63 bits. Use unpadded zero-based
indices, zero for unused fields, rightmost cell index fastest, roots 0–511 within cell,
fit repeats 0–31. Use split `interval`, stream `bootstrap`, step 0–9999 for one paired
draw vector per resample. Pin CPython 3.14.5 Random per key with integer seed, randrange
for bounded draws, forward Fisher–Yates for permutations.
Take the first $r$ permuted positions for the mask.
Use streams `suffix`, `offer`, `mask` in each split.
Number cells by length, list and ascending score in table order. Draw bits and list index with bound two.
Keep each trial together across both arms and all prices. Count simulated potential outcomes
once per trial and controller spending separately.

Fit retained increment on all monomials through degree three in $(1/n,i/n,r/n)$.
Use the v1.1 binary64 DGELSD recipe (one thread, cutoff $10^{-14}$, ridge $10^{-6}$ on
nonconstant terms in mean squared loss). Log ranks and spectral conditions before and after
augmentation. Three distinct lengths make the cubic in $1/n$ dependent by construction.
Record infinite condition for deficient rank. Require full rank after ridge.
One fit serves both arms. Clip each prediction to $[0,n-i]$. Use the offered value for the informed arm.
Average the two clipped, unrounded values for context. Round each final forecast once to 12 decimals, nearest ties to even.
Compare as rationals. Check hiding, list permutation invariance and identical forecast
digests across prices.

Publish a prediction-only commit before **anyone** computes a validation map.
Record its full SHA and SHA-256 of each file in a reviewed manifest supplement with grid, weights,
code, fit digests and rules. The coordinator verifies publication and order. Dispatch scoring only
within the exact Science Review decision after explicit clearance. The scoring commit must descend from the freeze and verify every byte before
use. Record both SHAs, receipt times and first computation. No validation fixtures.
Freeze `screen.jsonl` with raw and final price-independent predictions for both draws,
all cells and refits. Withhold exact evaluation gains, price tags and outcomes until scoring.

## Exact test

Score the exact rules first, then the frozen fits. Use the three fixed prices above plus
the exact lower gain, mean, higher gain and midpoint of lower and mean. Keep duplicate tags.
The last four use oracle prices. Only the mean-price test below is primary. At each tag integrate over both offers and the full gain
law. Record squared error against $\Delta$, execution fractions, both switch directions,
charge $ga$, gaps to exact policies and $(a_r-a_c)(\Delta-g)$ for execute indicators,
including zero for agreements. Retain the same fields on replay.

Primary at $g=m$ on scores satisfying $u_{low}<m<u_{high}$. Average scores equally within each $(n,A)$,
then average the four configurations equally. If any is empty the test is unavailable.
Show counts and unrestricted summaries too.

For each learned contrast publish all 32 exact refit values, mean, sample SD and conditional
95% interval. Resample 32 whole refits with replacement 10,000 times, preserving pairings
and weights. Take sorted means 250 and 9,750 (one-based). This measures training variation
on this grid. Replay checks paths independently under identical draws and supplies no evidence interval.

Require positive lower endpoints for **both** context minus informed error and informed
minus context net gain. An upper endpoint at or below zero contradicts that component.
Otherwise an interval touching zero is inconclusive. Report each verdict even when the
other fails. The target is one-step screening at oracle prices. Audited terminal gain,
noisy retention and reinvestment remain separate. This optional comparison never delays
R1-SUBMISSION-MIN or changes the gate non-pass or D.3 contrasts.

## Admission and custody

Local must qualify the actual step and mask sampler by exhaustive injection and bounded draws
at lengths 6 and 8 under v1.1, including both objectives, initial laws, ties, budget, absorption,
index mapping and replay. The seeded fixture helper alone cannot qualify the adapter.
For checks before the freeze use development fixtures only. Before fitting, pin the driver, solver build, PRNG, commands, seed ledger,
tests, host, memory and storage in the signed stage manifest. Check both paper registries,
protected assignments and B D.3 for collisions including narrowed seeds. Reject unintended reuse.

Under [R1-SCIENTIFIC-AUTHORITY](../../../canon/SCIENTIFIC_AUTHORITY.md), route Paper B
alone through Design and independent Science Review as a `stage` case. No pooled test or
multiplicity claim. Require unconditional Science Review ACCEPT on this exact note, proposal,
budget and launch pins. Keep separate engineering reviews, the PLAN row and strict checks.
The coordinator verifies the current decision ID and dispatches only within its bounds.
Missing inputs, changed pins or a checker requiring the old signer block execution.
Compute uses one serial CPU lane, zero GPU or model calls. Apply [batch safeguards](../runbooks/BATCH_EXECUTION.md)
to eligible work. Reconcile IDs, intents, leases and charges before dispatch. Reserve peak
writes plus outstanding reservations and 5 GiB free. No automatic scoring, retry or release.

Seal raw inputs, fits, decisions, exact tables, replay and checks outside Git at
`<approved-private-root>/dacbench_b_cpu_v1/<manifest-sha256>/attempt-01/`
with exclusive creation, restricted access, immutable SHA256SUMS and terminal receipt.
Record manifest, seal digest, coverage by unit and child, failures, actual CPU, memory,
storage and authorized report under `docs/r1/reports/dacbench_b_cpu_v1/`.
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
