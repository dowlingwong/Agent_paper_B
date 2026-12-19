# When Is Looking Ahead Worth It?

**Paper C · ICML argument outline · 19 December 2026 · R1-BC-EFFECT-SIZE**

**When does looking ahead help?** Changing a decision can matter even when the
controller cannot tell which way to change it. We separate how much a controller
could gain with knowledge of the environment, how much it could gain from the
available clues, and how much the fitted rule achieved. In synthetic worlds, a rule trained on
noisy clues improved a single decision when one mechanism shaped later
search. With opposing mechanisms the interval included zero. With no
mechanism the rule caused harm. On digits, the fitted rule recommended
keeping all 15 late candidates. That stopped the real study before any
fresh test. The [exact controls](exact-controls.tex) compare timing policies
on a fixed grid. We have no live search result for Q1 or comparison of
learning methods for Q3.
The [theory](theory.tex) awaits proof review. The [development reading](previews.tex)
keeps the unmeasured outcomes separate.

For the timing comparison on page 3, use the one-page section above
with `booktabs` and `tabularx`. The [corrected report](../../reports/paperc_exact_controls_20261217/score/REPORT.md)
and [released values](../../reports/paperc_exact_controls_20261217/score/result.json)
support separate endpoints under the [Science verdict](https://github.com/dowlingwong/Agent_paper_B/blob/b5f01d374342ff4224f033e940fd72581ce18acc/reports/20261217-paperc-exact-controls-stage-v2/SCIENCE_RESULT_VERDICT.md)
(ACCEPT, limited support). The digits study stays closed. Fresh estimates remain unmeasured.

## Page 1 · Would you keep this edit?

A search for a digits classifier has just trained a candidate. Its measured accuracy
ties the incumbent's. Both choices are legal. Suppose **10 of 20 candidate runs and
70 of 80 proposal calls remain** after this measurement. Keeping the candidate changes which model the proposer
will edit next. Discarding it leaves the old model in place. Which choice gives the
better classifier when the search ends?

This example uses the [digits feasibility budgets](../../reports/paperc_digits_e2_fork_20261206/RESULT.md).
Each candidate run used one proposal call. All 96 branches exhausted their run
budget with calls to spare.
The candidate has already been paid for. The question concerns keeping it (E2).
Deciding whether to run it (E1) would require a prediction before seeing the score.
A tie in one measurement can hide a real quality difference.

**What we learned.** We asked whether a forecast of the final accuracy
difference could tell us when to overturn an immediate choice. At all 15
eligible late decisions it recommended keeping the edit. A rule that ignores
the state gives the same answer. Even a gain over the immediate reference
would leave open a simpler explanation. Perhaps that reference discards
measurement ties too readily. We next ask what would let us distinguish
a change in threshold from a reason to look ahead. Deployment (Q1) and the
value of trajectory learning (Q3) remain separate questions.

## Page 2 · How large a mistake can one choice make?

Use [the theory draft](theory.tex) here **only after proof clearance**.

**Identity, loss and sign condition · proof review pending (R1-PROOF-POLICY).**
Compare keeping and discarding at the same history and budgets. Measure accuracy
in expectation over fresh audit seeds. Let $m$ be the immediate keep advantage and
$C^\pi$ the difference in subsequent progress under the same continuation $\pi$.
The terminal margin is $q^\pi=m+C^\pi$. Both rules discard on ties. The immediate
rule with known $m$ loses $|q^\pi|$ when its choice differs from the best single
intervention followed by $\pi$, and zero otherwise. If $|C^\pi|<|m|$ the choices
agree. A large effect in the same direction also preserves the choice.

**Loss on a reversal · proof review pending (R1-PROOF-POLICY).** On a reversal
the loss is exactly $\lvert C^\pi\rvert-\lvert m\rvert$. Only the part of the opposing effect that
exceeds the immediate advantage costs accuracy. At a terminal tie a changed
action costs nothing. At an immediate tie, discarding can lose the entire
positive terminal margin. Figure 1a shows both boundaries.

That calculation assumes knowledge of the conditional means. The deployable reference
uses $\widehat m$. A switch away from that reference need not be an oracle reversal.
The empirical test needs an out-of-sample recommendation before the choice and a fresh
measurement of both terminal outcomes. Counting sign changes after seeing the answers
would give the controller information it cannot use.

**How much of the gain is visible?** Suppose two equally likely worlds give identical
clues but opposite terminal margins of equal size. Knowing the world lets us keep only
in the favorable case. A learner with no distinguishing clue cannot improve on discarding.
The example in [the theory draft](theory.tex) shows how the best gain grows as the clue
becomes more reliable. Use one continuation in both branches. A full-information rule
knows the world law and still faces random future outcomes.

## Page 3 · When is information worth a run?

Use the [exact E-SYN development study](../../../../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
to isolate timing. With exogenous proposals, no feedback or new information and fixed
prices of 1/16 and 1/8, both rules made identical decisions on all 32 paired seeds at
each price. Under a hard cap, even a one-step rule prices a run using the remaining
budget. The planner also accounts for how it could use a signal later. Both see the
same proposals, have three runs and three calls, and can request verification.

| Verification cost and timing (accuracy 3/4) | Budget-aware one-step | Planner | Paired gain |
|---|---:|---:|---:|
| One run, before D | 3/8 | 9/16 | +3/16 |
| One run, before E | 3/8 | 1/2 | +1/8 |
| One run, after E | 3/8 | 3/8 | 0 |
| Verification costs two runs, before D | 3/8 | 3/8 | 0 |

An early signal lets the planner choose between D and E. Waiting until D has passed
removes one option. Delivery after E leaves no decision to change. With early delivery
at one run, accuracy 1/2 or 9/16 adds nothing, 5/8 adds 1/16 and perfect information
adds 7/16. Even in the first row the planner lost on four false positives, tied on
16 seeds and gained on 12. These are exact means over the finite law, with no sampling
interval. Both policies always kept the current edit C. **The intervention here is
verification.** The +3/16 compares whole policies. Keep this table separate
from Figure 1, which concerns a single keep decision.

**Illustrative keep/discard example ([plan §3, step 2](../../../../canon/PAPER_C_PLAN.md)).**
Give the incumbent and candidate known qualities. After E2 allow at most one
more proposal and run. Draw a follow-up edit from a finite menu using a table
of probabilities indexed by the ledger. A hidden binary type determines its
gain on the retained model. The same continuation in both branches runs the
edit if both credits remain and keeps it only if its conditional mean gain
is positive. It sees the edit and may observe a signal about the type before
that final choice. Hold all other observations fixed.

**Exact example · proof review pending (R1-PROOF-POLICY).** Suppose $m>0$.
One possible follow-up improves either model by $g>0$ and the other adds
nothing. With credits left for the follow-up, let the chance of the useful
edit be $p_K$ after keep and $p_D$ after discard. Its identity reveals its
gain. Then $C^\pi=(p_K-p_D)g$. Discarding wins strictly when
$(p_D-p_K)g>m$. At equality the choices differ but the loss is zero.
With a common proposal law the immediate choice wins. This isolates the
effect of the ledger without giving either branch extra resources.

**Can noisy clues tell us when to reverse a choice?** In [synthetic worlds](ORACLE.md)
we know exactly how keeping a candidate affects later search. It can change
when useful information arrives, which edit comes next, or how much that
edit helps. A controller sees only the immediate gain, the remaining budgets
and noisy clues about these mechanisms. We fitted a linear rule for each
budget and locked its choices before scoring both branches in held-out worlds.
Both branches used the same continuation. The immediate rule kept only edits with a positive
immediate gain. We scored each switch by its effect on terminal gain,
including losses. Agreements scored zero.

**Mean terminal gain per decision over the immediate rule (Figure 1b).**
The [published scores](../../../../paperC/docs/reports/oracle_v3/score/verdict.json)
use additive synthetic units. The last column compares the observed mean with
the [advance prediction](PREDICTION.md#prediction-and-decision-fixed-before-training).

| Group | Profiles | Mean | Approx. 95% interval | Verdict | Mean minus prediction |
|---|---:|---:|---|---|---:|
| All, including null | 37 | +0.000128 | [+0.000120, +0.000135] | Improvement | −0.000001 |
| Single channel | 12 | +0.000442 | [+0.000439, +0.000445] | Improvement | −0.000015 |
| Opposing channels | 24 | −0.000005 | [−0.000015, +0.000005] | No improvement established | +0.000005 |
| Null control | 1 | −0.000464 | [−0.000485, −0.000443] | Harm | +0.000014 |

Each training sample gives one gain per group. We averaged all 125 possible
clue combinations by their probabilities and weighted the 17 immediate
margins, four budgets and profiles within each group equally. The intervals
show variation across the same 32 training samples in each row
($\bar d \pm 2.04s/\sqrt{32}$, with $s$ the sample standard deviation).
They are marginal intervals. We rounded only after computing each quantity.

With one channel the rule gained in all 32 training samples.
When two channels favored opposite choices, their effects could cancel.
The rule gained in 11 samples and lost in 21. The interval spans zero,
leaving the direction unresolved. With no channel, the immediate choice
was already optimal and noise prompted costly switches in all 32 samples.
The joint criterion required a positive lower bound overall, with a single
channel and with opposing channels. **It failed as predicted** because the
opposing group fell short. We report the null control separately and include it in
the overall mean.

This [reviewed calculation](../../reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md#result-review-13-dec)
demonstrates what can happen under the specified synthetic laws. It supplies
no empirical evidence about real search histories, deployed policies (Q1)
or learning methods (Q3). The digits STOP stands.

**Reading the scale.** The overall mean is 1.28 additive units per 10,000 independent
decisions drawn from this mixture. This change of units does not predict the cumulative
gain along a search. A single campaign changes the histories a controller will encounter.
A small number alone cannot tell us whether the gain is close to the attainable value.

**Planned comparison, separate from the published joint test.** Use the
[§4I information bounds](../../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#i-effect-sizes-and-information-limits) to put the fitted gain beside two benchmarks.
The full-information rule sees the environment. The observable rule averages all compatible
environments using their cue likelihoods and then acts. Compare their gains over the same
immediate action. Show the cost of hidden information and the shortfall of the fitted
rule separately. Evaluate the rule chosen for the mixture within each group. Keep the
losses on null profiles and any missed gains on opposing profiles visible. Report a share
only for a positive denominator and retain absolute values. The new ceilings and the
five-level reliability curve await verification and an evidence verdict.

## Page 4 · Can we tell a useful switch from a preference for keeping?

The [development feasibility study](../../reports/paperc_digits_e2_fork_20261206/RESULT.md) drew
one point uniformly from each of 24 reference searches across the full budget.
Two paired repetitions per point gave 48 pairs and 96 branches. Keep minus discard
averaged +0.000168 immediately and +0.001114 at termination. These averages describe
forced choices. They give no estimate of the payoff from predicting when to switch.
The [review](../../reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md) distinguishes
15/24 measured ties from 12/48 immediate and 10/48 terminal audit pairs tied across
all ten seeds. The reference naturally kept once. Always keeping would change 14 of
the 15 late decisions (0–10 runs left after charging). All 24 selected points passed the eligibility check.

### Why the digits study stopped

We applied [Q2 v2](https://github.com/dowlingwong/Agent_paper_B/blob/21f2f1cb784a596a87741a2741cac9baaca48931/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md)
to the [development roots](https://github.com/dowlingwong/Agent_paper_B/blob/e52bb5aaff9d954c578d3b107f35a5009fa1cfb5/docs/r1/reports/paperc_q2_dev_freeze_20261213/README.md).
The immediate reference $a_0$ keeps only for a positive forecast. Two
depth-one trees used the same standardized forecast, remaining fractions
of runs and calls, trial index and measurement tie flag. Each root had
selection probability 1/20. We averaged its two paired differences before
fitting. One tree predicted terminal gain ($a_1$), the other immediate
gain ($a_I$). A positive leaf keeps, a negative one discards and zero
copies $a_0$. The constant rules always keep ($a_K$) or discard ($a_D$).

| Rule | Keeps among 15 late decisions | Differences from the terminal rule |
|---|---:|---:|
| Terminal tree | 15 | 0 |
| Immediate reference | 1 | 14 |
| Immediate tree | 11 | 4 |
| Always keep | 15 | 0 |
| Always discard | 0 | 15 |

The terminal tree split on a measurement tie. Both leaves predicted a
positive gain. Ten of the 15 late measurements tied. Each of the 15
predictions still said keep when we excluded that root from fitting.
The immediate tree retained its split feature in only 14 of 24 refits,
below the required 16. The [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/425854ac531823e004e523d257a9505754ce7bf1/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md#freeze-review-13-dec)
confirmed the stop. Across late roots the mean of the two terminal
differences was positive for 11, zero for three and negative for one.

**Interpretation.** These features predicted no change of sign at this
decision. Without a predicted discard group, we lack support for a
state-dependent rule. A reference threshold that rejects too many ties
could explain the pattern. The data cannot establish that the immediate
rule suffices or exclude an effect of later search. We stopped before
sizing or collecting a fresh sample. We will not tune another split on
these roots.

## Page 5 · What a single decision could have established

The closed design shows why 14 changes from the reference would not
settle the question. Figure 2 describes the proposed test. Each fresh
reference search would contribute one uniformly selected eligible point
with 0–10 runs remaining. The proposer (Gemma 4 31B-it, thinking off),
forecast, legal actions and budgets would stay fixed. All five actions,
selection probabilities and input hashes would be locked before the fork.
An empty root would receive no score or replacement.

After replay checks, both copies would start with the same history, random
cursors and remaining caps. One would keep and one discard. Both would
continue under N0 with paired random streams, two repetitions and ten fresh
paired audit seeds per repetition outside the controller. A missing branch
would stop the study. An actual tie would count.

For comparator $c$, let $\bar D_i$ average the two audited terminal
keep-minus-discard differences for root $i$. The proposed score was
$Z_i(c)=(a_{1i}-c_i)\bar D_i$, averaged equally over eligible roots.
A change to discard reverses the sign. Agreement contributes zero.
Against always keep, every development recommendation agrees. We lack
the fresh distribution of positive, negative and zero payoffs for Figure 3.

**Meaning of the score · proof review pending (R1-PROOF-POLICY).** Let
$\ell^\pi(a)$ be the loss of action $a$ against the best single intervention
followed by N0. With locked actions and a conditionally unbiased paired difference
at the sampled decisions, $\mathbb E[Z(c)]=\mathbb E[\ell^\pi(c)-\ell^\pi(a_1)]$.
This measures how much expected loss the rule avoids, including the damage from
bad switches. Beating always keep requires useful discards on average. Beating
always discard requires useful keeps.

The proposed paired 95% Student intervals would have tested comparisons
in order $a_0\to a_I\to a_K\to a_D$, advancing only on a strictly positive
lower endpoint. The first unmet or unavailable comparison would end
confirmatory testing. A gain over $a_0$ alone would leave immediate
forecast error open. Even gains over all four would leave the true
reversal rate unknown. No interval was estimated for this test.
The [unused previews](previews.tex) retain placeholders for that comparison.

## Page 6 · Q1 tests an entire search

**Policy improvement · proof review pending (R1-PROOF-POLICY).** In a finite
search with unchanged costs, dynamics, information and terminal objective,
suppose the exact N0 continuation margin is known at every reachable history.
Use its maximizing action at every free E2 choice and follow N0 elsewhere.
Backward induction gives expected terminal quality at least as high as N0's
from the same starts. See [the derivation](theory.tex).

The fitted rule can make mistakes even at familiar decisions. The planned Q2 test covered only
late decisions and leaves newly visited histories untested. Q1 also asks the
policy to beat a stronger budget-aware reference.
Start again on fresh paired roots. Choose the strongest eligible sequential policy on
development searches and freeze it. Compare it with a strong budget-aware one-step
policy that prices a run by finite-budget dynamic programming under exogenous
proposals, given both remaining caps. Retain the tuned static threshold as a secondary
reference. Match the immediate forecast, information, actions, proposer, start and
caps. Charge all controller-visible verification and re-audits. Exclude Paper B test
and D.3 instances and seeds, and keep development, fork and policy test blocks disjoint.

Measure each policy's final improvement over its start on ten fresh paired seeds.
Report differences in raw accuracy by paired campaign. Estimate the intercept
when regressing paired differences on centered audited start quality. Use the same
adjustment in power simulations and report uncertainty by root. Pair proposer and worker
streams and report the pairing achieved. Show costs, cap exhaustion, truncation,
failed trials and unsupported states by policy. Figure 4 places this estimate next
to its practical margin. A claim of comparable value needs a powered equivalence
test for these policies in this regime. Failure to show superiority leaves that
question open. **Pending** policy identities, support, power, paired estimates and costs.

## Page 7 · Q3 asks what trajectory learning adds

Preserve the [SPT-1 decision](../../../../paperC/docs/PLAN_ADDENDUM_20261119.md)
as amended by [PLAN §10](../../PLAN.md#10-open-decisions), especially R1-PAPERC-GONOGO,
R1-PAPERC-G-SETTLED and R1-PAPERC-RELEVANCE. Screen replay, decision relevance and stakes first.
A failed replay check stops the affected work for author review and leaves the node unassessed. On eligible nodes either check can open
training, without multiplicity adjustment at this screening step.

- Estimate variation across forks in the continuation difference $d$ (terminal
  minus immediate), separately by decision type. Use N0 and the independently
  tuned static N1 with two repetitions each, inverse selection weights and a root
  bootstrap. Require $\widehat\tau_d\ge0.5\delta_n$ and a positive 95% lower
  bound for its variance. Show the $0.25\delta_n$ sensitivity separately.
- Alternatively require cross-fitted N6 value per campaign, the Horvitz–Thompson
  sum of gains over eligible decisions in controlled epochs, at least $\delta_n$
  with a positive lower bound in the primary refit interval.

Report a failed screen as “not testable at this budget.” Passing only selects where
to test. On passing nodes compare frozen trajectory reinforcement learning (RL)
against the strongest eligible non-RL sequential alternative on fresh paired starts.
Include planning, imitation with dataset aggregation and contextual bandits where
feasible. Match information, interactions, tuning and deployment budgets.

For Q3 use one-sided superiority and two one-sided equivalence tests, each procedure
at $\alpha=0.025$, with Holm across passing nodes. For E-T0 the raw margin is
$\delta_n=\max(0.002,0.25\tilde s_n)$ using the frozen paired noise scale
(0.002 margin on digits). Show the half-margin sensitivity. Apply the same rules
to negative Q1 conclusions. If whole-pipeline simulation at zero effect gives
equivalence power below 0.80, declare equivalence untestable before collection.
Keep sample sizes and margins fixed.

Beside each paired gain and interval give training interactions including paid
continuations, training and tuning device-hours, and extra inference, verification
runs and calls per deployed campaign. Separate research audits and collection.
Only compute a break-even volume with an explicit value per gain and common cost
unit. **Pending** screen, methods, tests, costs and all Q3 outcomes.

## Page 8 · What would change a practitioner's choice?

- **Forecast error.** Does the matched immediate tree recover the same benefit?
  If so, improving the immediate forecast remains a plausible explanation.
- **Near ties.** Show measured and audited ties separately. A very small margin
  can change sign often while contributing little accuracy. Report losses too.
- **Information available at the time.** If the best visible rule has little to gain,
  ask whether a better observation is worth its cost. If the fitted rule falls well short
  of that benchmark, test whether it ignores useful clues or switches on misleading ones.
  Even a high fraction of a small opportunity may be worth less than a planner call.
- **Missing support.** Forced forks can compare actions at visited points. They
  cannot establish how often another policy would visit them. Leave uncovered
  states open. The development fit supplied no late discard group.
- **Information timing.** Ask which later choice could still use the signal
  after paying for it. The exact example loses all value after E.
- **Search progress.** In the digits records each trial spent one run and one
  call. Remaining fractions and trial index encode the same progress. A split
  on credits alone cannot distinguish the effect of scarcity from changes in
  the incumbent as search advances.
- **State shift.** Compare budgets, reached states and failure counts under each
  deployed policy. A positive Q2 with inconclusive Q1 would leave deployment value
  unresolved. A Q1 gain could also arise outside the late decisions tested in Q2.

Prefer the cheaper rule only where costs and a valid equivalence comparison support
that choice. Recommend lookahead for a tested regime only with a whole-policy gain
worth its cost. Reserve any RL recommendation for Q3. The current evidence motivates
these tests and leaves the practical choice open.

## Figure plan and evidence boundaries

| Figure | What the reader sees | Source and availability |
|---|---|---|
| 1a · Where the action changes | Horizontal $m$, vertical $C^\pi$. Draw $m=0$ and $C^\pi=-m$. Shade disagreements by direction. Draw equal-loss contours in each reversal region. Mark discard ties and the zero-loss terminal boundary. | [Theory](theory.tex) schematic only, proof review pending (R1-PROOF-POLICY). Keep the symbolic example separate from the fitted rule. |
| 1b · When does looking ahead pay? | Plot the four means and marginal 95% intervals on one horizontal axis in synthetic gain per decision. Draw a vertical line at zero. Put the overall mean above the three groups and label each interval numerically so the crossing at zero is visible. | [Released verdict](../../../../paperC/docs/reports/oracle_v3/score/verdict.json) and [checksums](../../../../paperC/docs/reports/oracle_v3/score/SHA256SUMS). Use the same 32 training samples in every row. Mark the failed joint criterion. |
| 1c · How much can the controller see? | Plot signed gain above the immediate rule against cue reliability. Compare known world, best observable and frozen learner. Mark the current law and show negative gains below zero. Give training-sample intervals for the learner. | Proposed Q2 diagnostic only. Use §4I after review. Keep the original joint criterion in 1b. |
| 2 · Which information arrives when | Reference ledger → uniform eligible point → locked inputs and actions → information cutoff → two restored branches → common N0 → paired audits. Mark both budgets and pre-fork costs. Show one call per run in the digits example. | Design diagram possible now from [Paper C §3](../../../../canon/PAPER_C_PLAN.md) and v2. Label as the closed design. No fresh cohort exists. |
| 3 · Who gains and who loses | Signed root scores by switch direction on a common accuracy axis for each comparator. Separate agreements from tied switches. Mark harmful switches, overall mean and paired interval. List empty roots and failures separately. | Requires released fresh actions and independent paired audits joined by root. No plot yet. The [feasibility means](../../reports/paperc_digits_e2_fork_20261206/RESULT.md) cannot supply this distribution. |
| 4 · Does the gain survive deployment? | Paired policy differences and intervals centered on zero with margin lines, separate static reference and aligned cost columns. Give eligible counts, scope and adjusted decisions. | Requires released Q1 campaigns, independent audits and cost records. No plot yet. Keep Q2 and Paper B estimates separate. |

## Editorial handoff

The [revision card](https://github.com/dowlingwong/Agent_paper_B/blob/8854c5225ab8eb57a0c1c2a834e918aef284a38f/tasks/writer/20261213-14-paperc-outline-fixes.md)
addresses the [outline review](https://github.com/dowlingwong/Agent_paper_B/blob/33cde22c7f9b7af12c270e5eec3d8755c1e6aa08/docs/r1/reviews/PAPERC_OUTLINE_REVIEW_20261213.md).
[Runbook §6](../../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)
and [batch rules](../../runbooks/BATCH_EXECUTION.md) keep a paired root intact. Batches
are scheduling units. The [v2 recheck](https://github.com/dowlingwong/Agent_paper_B/blob/86963992df7a6de8be7ce273a2e5d9ee58268c63/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
covered the development export and desk freeze only. Published
R1-PAPERC-Q2-DEV-FREEZE required the stop observed here. [Published PLAN §10](https://github.com/dowlingwong/Agent_paper_B/blob/e2dc93b4557dfd7091fa43ca967e8bf265786214/docs/r1/PLAN.md#10-open-decisions)
records R1-PAPERC-Q2-FREEZE-STOP on 13 Dec (h). No joint sizing, loss simulation, new real forks or
change to Q1 or Q3 follows. A different real study would need its own
support, costing, review and authorization.

For a local typesetting check load `amsmath` and `amssymb`, input `previews.tex`
once, then input `theory.tex` in the document. `\PCQTwoReading` selects
`\PCQTwoAlwaysKeep` for the reviewed development STOP. The unused fresh
previews retain their placeholders. Keep the status on each theory
statement until an independent proof check rates it ready with any required edits
applied and the coordinator records a matching derivation and edge case under
R1-PROOF-POLICY. A manuscript review alone does not clear a proof.
