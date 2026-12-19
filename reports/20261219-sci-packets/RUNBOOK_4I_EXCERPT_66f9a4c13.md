# Excerpt: runbook §4I at research main 66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91

Verbatim lines 843–1051 of docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md at 66f9a4c13ce53e0a57d1a4552a00bd1eab09eb91 (after the clarity addendum), for Science packets only.

### I. Effect sizes and information limits

**R1-BC-EFFECT-SIZE · 19 December.** These follow-ups explain how prediction, action and final
quality can diverge. They are separate from the frozen tests. The [work order](#paper-b-submission-priorities)
assigns owners. Distinguish published results, post hoc diagnostics and proposed tests at every
handoff. Record the input revision and permission, population, filter, denominator, missing cases,
command or arithmetic, units and output location. Use one stage and one result verdict for new
evidence under [the existing rules](../../../canon/SCIENTIFIC_AUTHORITY.md). Preserve earlier failures.

#### P0 · How much is lost on accepted and rejected edits?

Start with the [released C1 pooled table](../reviews/C1_FULL_FIRST_READER_REVIEW_20261213.md#31-pooled-rows).
The 520 keeps belong to Sweep 2 on seven primary tasks. P3 specifies the data split.
Keep Sweep 1, the eight-task sensitivity and independent development replays separate. Let $d$ be
the unrounded audited candidate minus incumbent on a higher-is-better scale. Use the existing
positive task margin $\delta_n$ in raw units. It differs from the run price and §4A's margin.

| Audited difference | Kept | Discarded after execution |
|---|---|---|
| $d\le -\delta_n$ | Loss at least the margin | Loss avoided |
| $-\delta_n<d<0$ | Smaller loss | Smaller loss avoided |
| $d=0$ | Exact tie | Exact tie |
| $0<d<\delta_n$ | Small gain | Small gain missed |
| $d\ge\delta_n$ | Gain at least the margin | Gain at least the margin missed |

Reconcile **188 / 162 / 170** for nonpositive, small positive and remaining positive keeps from
188, 350 and 520. Reconcile **1,078 / 443 / 174** for discards from 617 positive and 174 at or
above the margin out of 1,695. The near-zero count 1,446 combines both actions. It cannot
determine the severe accepted losses alone. With published task counts, let $N_-$ be total
audited minus near-zero minus both positive tails. If $K_0,D_0$ count nonpositive keeps and
discards, severe keeps lie in $[\max(0,N_--D_0),\min(N_-,K_0)]$. Sum task bounds, label them
as count bounds and leave unresolved cells missing. Preserve the published threshold-zero rates,
their intervals and label uncertainty. Never reconstruct individual protected records or repeat C1.

Where independent increments are available on authorized development records, show class count,
share, signed sum, mean per eligible decision and per root, worst loss and the share of total harm
among the worst 1%, 5% and 10% of keeps. Round tail sizes up and report sizes. Compute
$B=\sum_{\rm keep}[d]_+$, $H=\sum_{\rm keep}[-d]_+$, $M=\sum_{\rm discard}[d]_+$ and $U=B-H-C$,
where $C$ charges all runs under the fixed rule in the same units. Missed gain $M$ describes
the alternative and is never subtracted again. Separate skipped runs from measured discards.
Do not score unlabeled skips. Report paired changes on common support with agreements included.
Use a common task scale before pooling magnitudes, and show raw amounts within each task.
If harm is zero the concentration share is undefined. Break equal losses at the tail cutoff
by fractional allocation across ties. Check audit uncertainty only where independent estimates
are already available. An observed tie at finite precision is not evidence of zero true effect.
These sums describe local choices along a logged history. They cannot be added to terminal gain.
[The 181-edit replay](../reports/kev_decision_value_20261207/REPORT.md) illustrates the difference
between 22 avoided runs, one extra run and 21 net runs saved.

#### P0 · Which searches account for the difference?

1. Join [released D.3b](../reports/d3b_final_20261210/AUTHOR_TABLE.md) to D.3a by task and
   independent start. Verify 7 × 18 unique pairs for A5 minus A2. Orient raw terminal gains,
   subtract within pair and divide by the frozen task scale once. Reconcile +0.23093 task SD,
   the unadjusted 95% interval [+0.02845,+0.43340] and Holm p = 0.12872. Keep the five original
   contrasts. Show A5 versus LADDER as descriptive context with actual usage.
2. Plot all signed pairs by task. Give mean, median, lower tail, wins/ties/losses, absolute
   positive and negative sums and their top 1, 5, 10 and 25 contributions separately. Show all
   leave-one-task-out means. Check the two largest positive Climate contributions against both
   gross positive and signed net gain. Label the denominator. Report full and diagnostic means
   omitting the six largest positives, the six largest negatives, or the top two Climate gains,
   one deletion rule at a time. Show remaining counts, weighting and paired uncertainty. Label
   any pooled residual mean separately from equal-task means. Repeat ranking within resamples
   for deletion summaries. All deletions and chosen tasks are post hoc. None replaces the full estimate.
3. On permitted aligned traces match the pre-action incumbent, proposal, observations and budgets
   through the common prefix. Record the first proposal mismatch, execution/skip, verification,
   keep/discard or stop difference, call index, remaining runs and calls. Retain identical paths,
   unmatched starts and unobserved prefixes separately. A proposal mismatch precludes assigning
   an action difference there. Never match later rows by ordinal position after paths diverge.
   Tabulate subsequent usage, improvements and terminal differences by first event and timing.
   Without traces give coverage and stop at paired outcomes. These associations do not estimate
   the causal effect of switching the first action.
4. For A5, A2 and LADDER verify the same task, starting configuration, seed and audit block
   on each pair. With $Y$ the audited change from the starting score, split each arm first,
   $Y^+=\max(Y,0)$ and $Y^-=\min(Y,0)$. For A5 minus A2, LADDER minus A2 and A5 minus LADDER
   check $\overline{\Delta Y}=\overline{\Delta Y^+}+\overline{\Delta Y^-}$ on identical support.
   A positive second term means smaller losses below the start. In contrast, $[Y_A-Y_B]_+$
   describes the winning tail in step 2. Report exact score ties from unrounded endpoints
   separately from matching final configuration hashes. Equal endpoints cannot prove equal paths.
   Keep new summaries descriptive, with no change to the original tests.
5. Give per-task raw differences, paired spread and uncertainty, chargeable runs, proposer calls,
   call-cap stops and forecast service separately. Plot mean terminal gain against calls on
   the same 126 starts. For intermediate checkpoints show the reached denominator and common
   support. Mark unavailable quantities. With seven tasks, relate scale, proposal opportunities
   and losses descriptively. A metric maximum alone cannot identify reachable improvement.

#### P0 · What information is available at the decision?

Use [Q2's published synthetic design](../proposals/paperc_icml_outline_20261213/PREDICTION.md)
and [the manuscript derivation](../proposals/paperc_icml_outline_20261213/theory.tex).
Keep the same continuation, legal actions, 17 margins, four budgets, 37 equally weighted worlds
and 125 probability-weighted cue triples per world. Define $q_t$ as expected terminal keep minus
discard in world $t$ at the given margin and budget, averaging future draws first. For each visible
input $x=(m,w,n,r)$ average all compatible worlds with weights proportional to $P_t(r)$ before
taking the sign. Fit nothing to held-out outcomes. Break ties by discarding.

| Rule | Keep if | Information |
|---|---|---|
| Immediate | $m>0$ | Immediate margin |
| Full | $q_t>0$ | World law, no future draws |
| Observable | $E[q_t\mid x]>0$ | Known mixture and visible inputs only |
| Fitted | $m+\widehat C(x)>0$ | Frozen rule for each of the 32 training samples |

For each action $a$ average $(a-1[m>0])q_t$ to get its signed gain $G_a$ over immediate.
Check $G_{full}=(G_{full}-G_{obs})+(G_{obs}-G_{fit})+G_{fit}$, and verify
$G_{full}\ge G_{obs}\ge\max(0,G_{fit})$ on the mixture. Check exact ties and a counterexample
where averaging after maximization overstates feasible value. Report gains, losses on harmful
switches and gains missed on agreements with a suboptimal immediate rule. Score single, opposing
and null groups after locking the same observable action. Never condition that action on hidden
group identity. A subgroup optimum using disclosed membership is a different benchmark.
Give $G_{obs}/G_{full}$, $G_{fit}/G_{full}$ and $G_{fit}/G_{obs}$ for positive denominators.
Preserve the released failed joint test. Exact expectations have no Monte Carlo interval. Attribute
learner uncertainty to the paired training samples only. Keep earlier exploratory estimates out
of result claims until reproduced and reviewed.

Apply the [Science ruling on the exploratory calculation](https://github.com/dowlingwong/Agent_paper_B/blob/d71b1d31ec8fd5e7d2858c108eabd168c9bad463/reports/20261219-c-decomposition-reading/SCIENCE_RULING.md).
For a binary decision with immediate rule $b$ and alternative $a$, set $z=(a-b)q_t$. In this cost-free
choice define $B=E[z_+]$, $H=E[(-z)_+]$ and $M=E[1\{a=b\}([q_t]_+-bq_t)]$.
Check $G_a=B-H$ and $G_{full}-G_a=H+M$ exactly, overall and by group. Count events and
probability mass separately. Include zero-value switches and cancellations. Verify input and
recommendation digests, total mass one, discard at zero and the H3 example (world-wise
maximum averaged to 7/60, pooled maximum zero). Only $G_{fit}/G_{obs}$ measures the
fraction of observable gain recovered. Use ratios only on the mixture. A new approved
stage can check the calculation independently alongside the reliability grid. The original
calculation remains post hoc. Keep the failed joint test, all group intervals and null harm.
Writer -25 waits for the evidence verdict. Writer -24 and the independent proof check do not.

#### P1 · What changes with search phase or cue quality?

- **B · Prior.** Use common eligible development roots and the §4F lineage audit. Fix early,
  middle and late by the pre-action fraction of the original run cap spent (thirds, boundary
  to later bin) before scoring, unless an existing card fixes another schedule. Compare the
  training-only task prior, Kev and history-only on identical edits at one price and rule.
  Report RPS, predicted versus observed positive and no-effect frequencies, execute and keep
  changes by direction, benefit, harm, missed gain and net utility. Report root and edit
  coverage per phase, pre-action quality and remaining budget. Pair phases on overlapping roots
  as a sensitivity. Stage composition can change as searches stop. A pattern does not establish
  a time effect or held-out-stage transfer. No unavailable arm is imputed.
  [Coverage check](https://github.com/dowlingwong/Agent_paper_B/blob/bf65f5a33903f7ffd13a874626227ebfaa4ff329/reports/20261219-68-paperc-prior-reliability-by-phase.md)
  stopped before scoring. Submit the minimum development-only join to Science for scope
  review. Keep L1 fold priors, outcomes and forecasts together under the same frozen
  [selector rule](../../../r1/c3/selector_ranking.py) at price 0.1. Do not fill missing
  L1 records from M1. A proposal index can differ from charged runs. Require the number
  already spent before the action and the original cap or mark that phase unavailable.
  Check coverage for cuts at 25% and 75% as a sensitivity to the original thirds.
  For eligible probability vectors on the same bins, propose
  $p=w p_{prior}+(1-w)p_{history}$. Compare a constant $w$ chosen on separate source
  roots with $w=1-u$, where $u$ is the pre-action fraction spent. Use only past history.
  Retain the pure forecasts, track prior keep counts and incumbent quality, and apply the
  same price and actions. No scoring until scope and tuning support are established.
- **C · Reliability.** Proposed small CPU grid for the same Q2 mixture. For each channel use
  four independent signs with $p_k=(1+\rho t_k)/2$ for $\rho=0,3/8,3/4,1$ (none, weak,
  current, strong). For full information reveal $t$ directly. Even the strong finite signal is
  noisy. Leave future outcomes, world weights, budgets, continuation and evaluation margins
  fixed. Vary only the pre-action cues. Check the current law against the released benchmark.
  At zero reliability the observable rule recovers the immediate value by sign symmetry.
  Each weaker channel can be simulated by independently flipping stronger signs. Hence only
  the observable optimum must be nondecreasing. Test the frozen learner without retraining
  on its original input format. At disclosure, keep the strong cues and give the oracle the
  profile. A learner with no profile input retains the strong-cue action. Label this explicitly.
  Report every level including losses, missed opportunities and undefined ratios.
- **B · Selection.** Prepare [§4F](#f-generalization-and-outer-model-selection) from the completed
  ranking and cost study. Freeze the smallest useful difference, power, costs and independent
  roots separately. Compare Kev-Decision minus Kev-Pred against zero, with history-only and
  LADDER as references on matched budgets. Do not reuse confirmation starts or its budget.
  Follow the [L1 reading](https://github.com/dowlingwong/Agent_paper_B/blob/cab4229075c657d6e36bf667f25e11609cf2c22b/reports/20261217-l1-m1-reading/SCIENCE_RULING.md).
  For development, distinguish the original 2,141 labelled rows from two nested post hoc
  subsets. The 940 exclude exact matches on task, active configuration and edit. They
  include 405 same-task edits under a different configuration. The other 535 have no
  task–edit match. Keep the original selectors and the exact-match lookup with same-edit
  and history fallback. For a future novelty claim, group descendants and exclude matching
  examples across training, tuning and evaluation before scoring. A fresh root on a known
  task permits repeated edits. Reserve unseen-task claims for §4F L3.

#### P2 · Which decisions justify a paired fork?

Use [§4G](#g-learning-when-to-look-ahead) for a design only. Before outcomes, sample eligible
decision points on independent roots, including unflagged controls, and log inclusion probabilities.
Match on task, pre-action quality and remaining credits. Separate execute/skip from keep/discard.
Restore the same state and random streams, force the two legal actions, debit their actual costs
and continue with the same rule and caps. Audit both terminals on paired fresh seeds. Compare
early, random, uncertainty-based and predicted high-value points at equal call allowance.
Report signed value, wrong switches, root coverage, support and precision. No selection by realized
D.3 tails, reopening digits, new fork, large teacher study or new label sweep in this order.

#### Reporting and acceptance

For each result in the manuscript and slides, put the comparator, raw change (accuracy percentage
points or AUC as appropriate), task SD with its source, paired uncertainty, meaningful margin
when defined, runs, calls and measured service or compute costs together. Keep heterogeneous raw
metrics separate. For diagnostics with adequate support, resample paired roots within task, with
descendants together, then average tasks equally. Name the seed, replicate count and conditioning.
Preserve original intervals and multiplicity for published results. Give the fraction of attainable
improvement only relative to a stated feasible reference and positive identified gap on the same
population. A metric ceiling is a mathematical limit. It does not show what a controller can attain.
Mark missing cost or unsupported fractions as unmeasured, never zero. Retain unfavorable, tied
and unresolved results. Writer links each cell to its source, checks both B builds and the C excerpt,
and leaves confirmation estimates blank until the bound release and verdict.

For a standalone talk, lead each panel with a question and a one-sentence answer. For
acceptances show the denominator and unknown severity. For search phase label the evidence
gap until scoring is permitted. For D.3 show all tasks, both comparison policies and the
adjusted result. Define task SD as the median over material edits of the SD of paired score
differences (30 seeds per condition). It is a scale, distinct from the SE of the mean.
Only for §4A, translate 0.20 task SD as $0.20\sigma_d$ in each task's units, multiplying
by 100 for accuracy percentage points. The band concerns the equal-task contrast. Never
apply it retrospectively to D.3. For synthetic decisions use the immediate rule as zero
and distinguish theoretical opportunity, observable opportunity and realized gain.

