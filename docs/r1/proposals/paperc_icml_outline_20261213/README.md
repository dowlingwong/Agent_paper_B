# When Is Looking Ahead Worth It?

**Paper C · ICML argument outline · 13 December 2026 · writer/20261213-14**

**Draft for review.** Q2, Q1 and Q3 have no confirmatory findings. The figures below
are plans. [Theory](theory.tex) and [conditional readings](previews.tex) are LaTeX
inputs for discussion. The default reading is pending. The working title
asks a question. Remove any suggestion of predictable benefits if the test fails.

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

**Prediction for fresh forks.** At one eligible late E2 decision
per fresh digits search, a rule trained to predict the final difference will improve mean
independently audited terminal accuracy over the immediate reference, with the default
rule controlling the rest of the search. Could it simply keep more often, or estimate
immediate quality better? Test both explanations. Then ask what happens when the
controller makes every choice (Q1, the primary whole-policy question). Ask whether
trajectory learning helps only after comparing strong cheaper alternatives (Q3).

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
positive terminal margin. Figure 1 shows both boundaries.

That calculation assumes knowledge of the conditional means. The deployable reference
uses $\widehat m$. A switch away from that reference need not be an oracle reversal.
The empirical test needs an out-of-sample recommendation before the choice and a fresh
measurement of both terminal outcomes. Counting sign changes after seeing the answers
would give the controller information it cannot use.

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
from Figure 1, which changes a single keep decision.

**Proposed exact keep/discard world ([plan §3, step 2](../../../../canon/PAPER_C_PLAN.md)).**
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

Freeze rational probabilities and bounded accuracy tables before enumeration.
Change one channel at a time. Compare early delivery with a late or useless
signal, common proposal probabilities with ledger-dependent ones, and common
edit gains with gains that depend on the retained model. Include exhausted
budgets. Sum over edit, type and signal for each forced action. Record exact
margins, reversal regions and loss. Compare predictions locked from visible
history with the exact choices on held-out settings. Show missed and harmful
switches as well as gains. **Pending** parameter tables, review and enumeration.

## Page 4 · Can we tell a useful switch from a preference for keeping?

The [development feasibility study](../../reports/paperc_digits_e2_fork_20261206/RESULT.md) drew
one point uniformly from each of 24 reference searches across the full budget.
Two paired repetitions per point gave 48 pairs and 96 branches. Keep minus discard
averaged +0.000168 immediately and +0.001114 at termination. These averages describe
forced choices. They give no estimate of the payoff from predicting when to switch.
The [review](../../reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md) distinguishes
15/24 measured ties from 12/48 immediate and 10/48 terminal audit pairs tied across
all ten seeds. The reference naturally kept once. Always keeping would change 14 of
the 15 originally late decisions, before the proposed eligibility check.

Use [Q2 v2](https://github.com/dowlingwong/Agent_paper_B/blob/21f2f1cb784a596a87741a2741cac9baaca48931/docs/r1/proposals/PAPERC_Q2_DIGITS_E2_V2_20261213.md)
as a **proposal**. The immediate reference $a_0$ keeps when $\widehat m>0$. Fit two
weighted depth-one trees to the same eligible development points. Give both the
standardized immediate forecast, remaining fractions of runs and calls, charged
trial index and exact measurement tie. Change the training target from audited
immediate difference ($a_I$) to terminal difference ($a_1$). A positive leaf keeps,
a negative leaf discards and a zero leaf copies $a_0$. Include always keep ($a_K$)
and always discard ($a_D$).

Before considering a fresh study, reproduce all reference choices and recheck
eligibility on the original points, without replacing exclusions. Preserve inverse selection weights in fitting. Early examples support
training only. Require eight valid roots per split leaf including four late roots.
On eligible late roots require both actions, at least eight changes from $a_0$
and at least four each from $a_I,a_K,a_D$. Stop on late always-keep. Check the
v2 leave-one-root-out stability rules for both trees. Require negative held-out terminal
differences for predicted discards and positive ones for predicted keeps on average.
Report single-direction switches. Defer on insufficient support or instability.
No development export, fitted rule, precision clearance or cohort exists for this draft.

**Conditional development STOP.** The [review simulation](https://github.com/dowlingwong/Agent_paper_B/blob/b9da45a34ce1112d56ef4ab8127c652c3c7a287b/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
found that the earlier tree always kept on all 15 late roots in 71.3% of
20,000 simulated fits with no state dependence. If the revised rule matches
$a_K$ on every eligible late development root in a nonempty set, stop before
a fresh test.
A constant preference explains every recommendation there. The rule found no
way to distinguish which edits to reject. The value of switching on fresh roots
remains unresolved. Reframe the paper around the mechanism and this limitation.
That simulation cannot predict how often the revised fit would stop.

## Page 5 · Q2 tests one decision

Figure 2 follows a fresh reference search under $a_0$. Keep the proposer (Gemma 4
31B-it, thinking off), immediate forecast, legal actions and budgets fixed. Draw one
eligible point uniformly per root with 0–10 worker credits left after charging.
Require a valid finite measurement, an effective change and both actions legal.
Include a final decision with no further runs. Record exclusions, empty roots without
replacement and feature failures separately. Save selection probabilities, input
hashes and all five actions before either paired outcome. Keep later history hidden.

After natural and forced replay checks, restore both copies with the same history,
random cursors and remaining caps. Force keep and discard, then use N0 (default) on
both. Pair random streams within each repetition. Use two repetitions with separate
keys and ten fresh paired audit seeds per repetition outside the controller. Check
restoration and branch isolation. Keep agreements, ties, losses and cap exhaustion.
A missing branch stops the study under current rules. Never fill it with zero.

For comparator $c$, let $\bar D_i$ average the two audited terminal keep-minus-discard
differences for root $i$. Score $Z_i(c)=(a_{1i}-c_i)\bar D_i$. A change to discard
reverses the sign. Agreement contributes zero. Average equally over eligible roots.
An empty root has no score. Show selection probabilities and a visit-weighted
sensitivity separately. Figure 3 reports both switch directions, their conditional
payoffs and the overall estimate including agreements. Keep natural, randomized
(none proposed), forced and replay counts separate.

**Meaning of the score · proof review pending (R1-PROOF-POLICY).** Let
$\ell^\pi(a)$ be the loss of action $a$ against the best single intervention
followed by N0. With locked actions and a conditionally unbiased paired difference
at the sampled decisions, $\mathbb E[Z(c)]=\mathbb E[\ell^\pi(c)-\ell^\pi(a_1)]$.
This measures how much expected loss the rule avoids, including the damage from
bad switches. Beating always keep requires useful discards on average. Beating
always discard requires useful keeps.

Use the proposed paired 95% Student interval across roots. Compare in fixed order
$a_0\to a_I\to a_K\to a_D$, advancing only on a strictly positive lower endpoint.
End confirmatory testing at the first unmet or unavailable comparison. Show later rows as
descriptive. Against $a_0$, an upper endpoint below zero contradicts the prediction.
Touching or crossing zero leaves it unresolved. If the rule never switches or the
interval is unavailable, report why the direction remains unresolved. A gain against
$a_0$ alone leaves immediate forecast error open. Only gains against all four support
useful state-dependent prediction here. Even then the true reversal rate is unknown.
Use [the conditional copy](previews.tex) for the primary reading.

## Page 6 · Q1 tests an entire search

**Policy improvement · proof review pending (R1-PROOF-POLICY).** In a finite
search with unchanged costs, dynamics, information and terminal objective,
suppose the exact N0 continuation margin is known at every reachable history.
Use its maximizing action at every free E2 choice and follow N0 elsewhere.
Backward induction gives expected terminal quality at least as high as N0's
from the same starts. See [the derivation](theory.tex).

The fitted rule can make mistakes even at familiar decisions. Q2 samples only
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
- **Missing support.** Forced forks can compare actions at visited points. They
  cannot establish how often another policy would visit them. Leave uncovered
  states open. Restrict conclusions to supported late digits decisions.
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
| 1 · Where the action changes | Horizontal $m$, vertical $C^\pi$. Draw $m=0$ and $C^\pi=-m$. Shade disagreements by direction. Draw equal-loss contours in each reversal region. Mark discard ties and the zero-loss terminal boundary. | [Theory](theory.tex) schematic only, proof review pending (R1-PROOF-POLICY). State points await the exact E2 enumeration on page 3. |
| 2 · Which information arrives when | Reference ledger → uniform eligible point → locked inputs and actions → information cutoff → two restored branches → common N0 → paired audits. Mark both budgets and pre-fork costs. Show one call per run in the digits example. | Design diagram possible now from [Paper C §3](../../../../canon/PAPER_C_PLAN.md) and v2. Label as proposed. Future coverage counts unavailable. |
| 3 · Who gains and who loses | Signed root scores by switch direction on a common accuracy axis for each comparator. Separate agreements from tied switches. Mark harmful switches, overall mean and paired interval. List empty roots and failures separately. | Requires released fresh actions and independent paired audits joined by root. No plot yet. The [feasibility means](../../reports/paperc_digits_e2_fork_20261206/RESULT.md) cannot supply this distribution. |
| 4 · Does the gain survive deployment? | Paired policy differences and intervals centered on zero with margin lines, separate static reference and aligned cost columns. Give eligible counts, scope and adjusted decisions. | Requires released Q1 campaigns, independent audits and cost records. No plot yet. Keep Q2 and Paper B estimates separate. |

## Editorial handoff

The [revision card](https://github.com/dowlingwong/Agent_paper_B/blob/8854c5225ab8eb57a0c1c2a834e918aef284a38f/tasks/writer/20261213-14-paperc-outline-fixes.md)
addresses the [outline review](https://github.com/dowlingwong/Agent_paper_B/blob/33cde22c7f9b7af12c270e5eec3d8755c1e6aa08/docs/r1/reviews/PAPERC_OUTLINE_REVIEW_20261213.md).
[Runbook §6](../../runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md)
and [batch rules](../../runbooks/BATCH_EXECUTION.md) keep a paired root intact. Batches
are scheduling units. The [v2 recheck](https://github.com/dowlingwong/Agent_paper_B/blob/86963992df7a6de8be7ce273a2e5d9ee58268c63/docs/r1/reviews/PAPERC_Q2_REVISION_REVIEW_20261213.md)
accepted only the proposed development export and desk freeze for an author decision.
Approval is pending. Revisit simulation error and branch loss before sizing the
full sequence. No loss exception or retry is approved. Collection stays deferred
pending support, precision, review, Paper B gate and C1 progress, resources and a
separate signature. No action follows from a preview.

For a local typesetting check load `amsmath` and `amssymb`, input `previews.tex`
once, then input `theory.tex` in the document. `\PCQTwoReading` defaults to pending.
The named alternatives are `\PCQTwoSupport`, `\PCQTwoContradiction`,
`\PCQTwoUnresolved` and `\PCQTwoUnavailable`. Use `\PCQTwoAlwaysKeep` only for
the development STOP on a nonempty late set. Keep the status on each theory
statement until an independent proof check rates it ready with any required edits
applied and the coordinator records a matching derivation and edge case under
R1-PROOF-POLICY. A manuscript review alone does not clear a proof.
