# Does a forecast of the final gain ever recommend discarding a late edit?

**STOP · Paper C Q2 · development only · writer/20261213-16 item 3**

No. The terminal rule kept the edit at **15 of 15 late decisions**. It also
kept all 15 when each prediction came from a fit excluding that root.
A score tie separated two groups with different average gains, but both
averages were positive. Always keeping gave exactly the same actions.
These development points cannot tell us whether the forecast improves on
that simple rule. They say nothing about which policy wins on fresh starts.

[R1-PAPERC-Q2-DEV-FREEZE](../../PLAN.md) requires a stop here. Preserve
these rules for review. No tuning, replacement, fresh cohort or collection.
There is no predicted-discard group from which to estimate a planning
effect. No Student t interval, joint sizing simulation with branch loss,
qualifying size or fresh benefit follows. The four-comparison sequence
would require those checks before reconsideration. No change to Q1 or RL.

## From 24 selected points to 15 late decisions

The [independent input check](EXPORT_REVIEW.md) precedes this record.
We kept one selected trial per root. Each point had probability 1/20.
All met the same prospective conditions, including a finite comparison,
an effective change and two legal actions. No precondition failure,
divergence, incumbent repeat, effective no-op, forced action or missing
feature removed a point. The guarded first trial at s54074 stayed in the
early group. No selected point had zero suffix. A late decision has
0–10 worker credits left after charging the candidate.

| Selected | Eligible | Natural keeps | Campaign ties | Immediate audit ties | Terminal audit ties |
|---|---:|---:|---:|---:|---:|
| Early 9 | 9 | 0 | 5/9 | 4/18 | 0/18 |
| Late 15 | 15 | 1 | 10/15 | 8/30 | 10/30 |
| All 24 | 24 | 1 | 15/24 | 12/48 | 10/48 |

An audit tie requires equality on all ten paired seeds within a repetition.
A campaign tie concerns only that trial's measurement. The branches had
no recorded loss. The historical paired-state checks do not replace the
separate A/A trials required for any future stage.

## Rules recorded at the stop

Use raw accuracy differences. A positive prediction keeps, a negative one
discards and an exact zero copies a0. The reference a0 keeps only for a
strictly positive posterior mean. It kept only s54090. The two constant
controls aK and aD always keep and always discard, respectively.

| Rule | Left condition | Left prediction | Right prediction | Late counts L / R |
|---|---|---:|---:|---:|
| a1, terminal gain | Exact measurement tie flag ≤ 1/2 | +0.002383139 | +0.000352837 | 5 / 10 |
| aI, immediate gain | m/σ ≤ −0.138768995426744659 | −0.002071744 | +0.001288297 | 4 / 11 |

The terminal tree separates different measurements on the left from
equal ones on the right. Both leaves meet the minimum late count of four.
For aI the left leaf's four early observations average −0.005536213,
the four late ones +0.001392725. The direction in the combined leaf
depends on early examples. [Exact leaves and group means](leaves.csv)
include every refit.

## Late action profiles

Digits in each row read a1, a0, aI in order. One means keep. Held-out
predictions omit the entire root, including both repetitions.

| Profile | Full | Held out |
|---|---:|---:|
| 000 | 0 | 0 |
| 001 | 0 | 0 |
| 010 | 0 | 0 |
| 011 | 0 | 0 |
| 100 | 4 | 1 |
| 101 | 10 | 13 |
| 110 | 0 | 0 |
| 111 | 1 | 1 |

| Comparator | Full differences | Held-out differences | Required in full fit |
|---|---:|---:|---:|
| a0 | 14 | 14 | ≥8 |
| aI | 4 | 1 | ≥4 |
| aK | 0 | 0 | ≥4 |
| aD | 15 | 15 | ≥4 |

All differences go from comparator discard to terminal keep. See
[each decision](actions.csv) for the late flag, campaign tie, all five
actions, leaves, predictions and signed switches (a1 minus comparator).
The [profile counts](profiles.csv) include empty cells.

## Stability and the missing group

The [24 omissions per tree](stability.csv) include every root once.
No excluded observation could leave the fit unchanged by construction.
The a1 split feature recurred 22/24 times. No held-out late action or
retained action changed. The aI feature recurred 14/24 times, below the
required 16. Its three changed held-out late decisions were s54077,
s54087 and s54095. Only s54083 still received an immediate discard.
Across refits aI changed 72 retained decisions, 34 late, counting the
same root again when another omission changed its decision.

| Held-out a1 group | Roots | Observed terminal mean | Sample SD | Mean leaf prediction | Prediction SD |
|---|---:|---:|---:|---:|---:|
| Keep | 15 | +0.000900650 | 0.001748173 | +0.000798049 | 0.000956884 |
| Discard | 0 | unavailable | unavailable | unavailable | unavailable |

Removing one contribution at a time from the 15 held-out predictions
puts the observed group mean between +0.000577007 and +0.001084361,
and the mean prediction between +0.000648628 and +0.000843446.
At least four predictions per action were required. A missing mean
cannot be replaced with zero or a hypothetical input. The immediate
rule's stability failure would also defer the comparison.

## Reproduction from the four development tables

Follow [design v2](https://github.com/dowlingwong/Agent_paper_B/blob/21f2f1cb784a596a87741a2741cac9baaca48931/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md)
at SHA-256 `47aa6481c496bc9174e43bed7ad2b40b3aa7a743f0a4b4420a5695ec6dc8dab6`.
Use Python 3.11.5 binary64 and the exported G2 prior. Recompute H as
candidate minus incumbent, then m in the reference operation order.

    m = mu + tau**2 / (tau**2 + sigma_cmp**2) * (H - mu)

After computing features use exact fractions of round-trip decimal strings.
For each root average its two q values for a1 and its two immediate values
for aI. Fit on all 24 and again on each 23-root subset. Normalize inverse
probabilities within the fit, giving each root weight 1/24 or 1/23.

1. Consider m/σ, remaining runs divided by 20, remaining calls divided by
   80, charged trial index and exact measurement tie (0 or 1), in that order.
2. Enumerate midpoints between adjacent distinct values for each feature.
   Put equality on the left. Record weighted squared deviations from each
   child mean, summed over both children. Subtract that loss from the
   unsplit weighted loss. [All 2,440 candidates](losses.csv) include
   weights, child counts, eligibility, losses and reductions as fractions.
3. Require at least eight roots per side. Maximize positive reduction,
   breaking ties by feature order then smaller midpoint. Otherwise take
   the constant mean. Inspect late support after choosing the split.
   Store exact thresholds and means separately from display decimals.
4. Predict each omitted root with its own refit. Compare retained decisions
   with the full fit. Group held-out terminal differences by held-out a1
   action. The always-keep stop precedes any simulation or size choice.
