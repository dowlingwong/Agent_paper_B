# Review · matched information ablation design v1.0 (writer/20261213-10)

**13 December 2026 · independent reviewer (did not write the design) · development design review only.**

| Item | Value |
|---|---|
| Under review | `docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md` on branch `writer-20261213-10-information-ablation`, tip `7a34f8d32cc881333a116ebac13015f6b99ce9da`, SHA-256 `d463b536…0b69` (matches the report) |
| Report | `origin/coord/writer` `5c72b7780`, `reports/20261213-10-information-ablation.md` |
| Card and scope | `coord/coordinator` `tasks/writer/20261213-10-design-information-ablation.md`, `tasks/local/20261213-05-information-ablation-design.md` with the 13 Dec addendum |
| Governing text (main `bc28e7230`) | runbook §4A, PAPER_B_PLAN §1, `canon/agents/design/SOUL.md` |
| Evidence read | released aggregates only: `kev_decision_value_20261207/`, `p4_phase2_learning_readout_20261207/cells`, `qwen4_kev_scoring_20261206/REPORT.md`, `d3a_analysis_20261201/`, `d3b_final_20261210/`, and the released D.3a G7 table `d3a_g7_20261201/r1_d3_outcome_v2.json` that the design names for §3. No sealed, test, gate or C1 material, no host access, no server run. |
| Reviewer scripts and outputs | [`information_ablation_review_20261213/`](information_ablation_review_20261213/) (Mac Python 3.14.5, NumPy 2.4.6, run with `python3 -I`) |

## Verdict

**REVISE BEFORE THE INVENTORY ROW IS PRESENTED. The design is sound in most respects. Three blocking items are cheap to fix and must be frozen before any count is seen.**

The inventory is honest. Missing fields are listed as Compute requests with paths, counts and hashes,
not guessed. The arms share the rule layer, price and verification access as the governing spec requires,
and the estimators meet §4A item by item. Both Python blocks reproduce byte-identically. The precision
section does not oversell its result. The three problems below concern what the shuffled contrast identifies,
whether the frozen matching rule can meet its own coverage flag, and what the pacing check actually separates.

## Blocking items

### B1 · §4A's context-only check is missing, and Kev's input makes it essential

§4A says the shuffle "disrupts any unmatched context as well as edit identity. Use the context-only model
to check it." The design acknowledges the confound ("A difference alone cannot isolate edit semantics")
but specifies no check. The Kev prompt (`r1/c3/train/serialize.py`) contains the node description,
budget, **incumbent configuration and metric, and the full ledger history** (oldest lines dropped first
when too long) as well as the edit. A whole-vector rotation across starts therefore swaps the edit,
the incumbent and the history together. Matching fixes task, mode, worker half and edit class only.

Hx cannot serve as the check. Three of its four grouping features (task, mode, worker half) are matching
strata. Rotating Hx inside a cell would change only the "any previous keep" flag.

**Required change.** Freeze a CPU-only context model now. Use the featurizer's state features with
every proposal feature removed (credits, calls, incumbent metric, prior keeps, last increments,
history length and dropped-line count), fit on the 757 training rows only, with no LLM inference.
Apply **the identical rotation** to its vectors. Report aligned-minus-rotated utility and RPS for this
model beside F−S as the residual-context component. State in advance that F−S is read as edit alignment
only to the extent that it exceeds this component. As an optional secondary, use a within-root donor:
an adjacent proposal in the same mode history and worker half. It holds history nearly fixed and
changes the edit, but it departs from the "independent roots" rule, so it must stay secondary.
Also add the per-row prompt metadata (history lines kept and dropped) to the Compute count request.

### B2 · The frozen triple rule is predicted to fail the design's own coverage flag

§2 trims each cell to the minimum count over three starts and flags "insufficient coverage" with
fewer than four tasks or under 50% of 181 edits retained. Under the design's own occupancy model,
all seven tasks plus 50% retention occur in **23.2%** (one edit class) and **0.08%** (two classes)
of draws. The rule chosen before inventory is therefore expected to make the replay uninformative.

Rerunning the same model with the same seed and two untrimmed donor rules
([`support_rules.out`](information_ablation_review_20261213/support_rules.out)) gives:

| Rule (same synthetic occupancy) | One class: median rows (5–95%) / all tasks and ≥50% | Two classes |
|---|---|---|
| Design: trimmed triples | 84 (69–99) / 0.232 | 63 (48–78) / 0.0008 |
| Every row whose cell holds all three starts, no trimming | 142 (120–160) / 0.891 | 99 (78–117) / 0.479 |
| Every row whose cell holds ≥2 starts; donors = all rows of the cell in other starts | 179 (173–181) / 1.000 | 165 (156–172) / 0.9999 |

**Required change, decided before any count is returned.** Make the untrimmed donor-pool rule primary.
Weight donors equally by donor start and then by row. Compute the exact point estimate by enumeration.
Measure permutation spread by seeded draws of one donor row per recipient. Keep the rule's no-self-start
constraint. Report effective donor starts per recipient, which can be 1, and recipient–donor gaps.
Retain the multiset-preserving triple rotation as a prespecified sensitivity. The donor pool does not
preserve the cell's vector multiset, so S's execution rate can drift from F's; report both rates (N5).
Any alternative is acceptable only if it is fixed before the inventory, because
choosing a matching rule after seeing cell counts, even without outcomes, invites a forking path.

### B3 · The offline "fixed pacing" check does not separate pacing; relabel it and add the D.3-side check

The replay applies each rule to logged states with "no update of later states". No budget is consumed,
no call cap can bind and no proposal is lost. Forcing one execution in both arms is valid **keep-only
attribution on a common executed set**, which §4A requires. It is not a pacing control. The addendum's
alternative concerns live D.3 campaigns. There A2 reached the 80-call cap on four tabular starts,
and the released table shows why: those campaigns had 62–68 **rule skips** (no-op or duplicate
proposals) out of 80 calls, and no value skips. The pacing channel is a trajectory effect of
duplicate loops under the shared rule layer, which no logged-state replay can reproduce.

**Required change.** (a) Rename §2 item 3 "keep-only attribution (forced single execution)" and drop
the pacing claim. (b) In §3, add per arm and task for A0, A2, A5 and LADDER: rule skips, value skips,
duplicates proposed and executed, and calls per executed run, all with paired differences. Also add
the run-matched audited $Y(w)$ at w = 5, 10, 15 from the released `y_raw_w`, with missing-w counts.
At w ≤ 10 every campaign has spent exactly w runs and no cap has bound.
(c) Because this reviewer has now seen those values (below), label them **post hoc descriptive**,
not pre-declared.

What the released tables already show ([`tabular_pacing.out`](information_ablation_review_20261213/tabular_pacing.out),
[`run_matched_yw.out`](information_ablation_review_20261213/run_matched_yw.out); node-SD units, tabular_mlp, 18 starts):

| Contrast | Final | Share from A2 cap-stop starts (sum/18) | Mean on the 14 non-cap starts | At w = 10 runs (all 18, no cap bound) |
|---|---:|---:|---:|---:|
| A5 − A2 | +1.163 | +0.191 | +1.249 | +0.594 |
| A2 − A0 | −0.652 | −0.222 | −0.553 | −0.517 |
| A5 − LADDER | −0.026 | n/a | n/a | +0.385 |

Cap stops left 16 of 360 A2 tabular runs unused, against 9 for A5, which stopped once on tabular.
Splitting by cap stop conditions on a post-treatment event, so this is descriptive only. The pattern
still argues against the narrow version of the alternative. Most of the tabular A5−A2 gap lies on
starts where A2 never hit the cap, and about half of it is present at a matched ten runs.
It cannot rule out the broader version: A2 trajectories that loop on duplicates differ from A5's.
That is a search-dynamics difference, and only the live F-versus-M comparison or the §5 common-clock
check can attribute it to edit information.

## Item-by-item check

**(1) Inventory — honest; one released fact was missed.** Counts I could check match: 181 edits on 21
starts; per task 19/16/29/29/23/27/38; a ceiling of 171 for triples; 757 training rows; validation
371 = 58 MLAgentBench + 108 MLGym + 205 T0; full-roster RPS 0.02407 versus 0.02134 for the task mean.
Host-only fields are routed as Compute requests (paths, counts, SHA-256 only) with stop rules, which is
correct. **N1:** the released P.4 learning cells already give the Sweep 2 T0 dev counts per node:
digits 19, breast-w 16, climate 29, credit 29, ionosphere 23, sonar 27, tabular 38, WDBC 24. The
seven non-WDBC counts equal the 181-row roster task by task (sum 181; plus WDBC, 205). Full A5 vector
coverage is therefore count-consistent. The ID join must still confirm it, but the design should cite
this rather than call overlap simply "unknown".

**(2) Arms and shared settings — matched except as noted.** F, S, T, Hx, C and A2 share the index rule,
keep threshold, recipient σ_node and σ_cmp, price 0.1 σ_node and no verification. Only the
probability vector changes, and the table says which rows carry calibration. Greedy and LADDER use their
own rule layer, are labelled context and receive the same eligible set. S averages rule outcomes over
both rotations, not vectors, which is correct. Outcomes stay on their rows and self-matches are
impossible. Unsupported strata, trimmed rows and effective donors are reported. Edit identity is
not isolated: see B1. **N4:** C includes the recipient's own vector in its task mean (weight 1/n of the task's
matched rows, large when few rows survive). Use a leave-own-start-out mean to match the no-self-match rule.

**(3) Estimators — compliant.** Aligned-minus-shuffled utility averaged over orientations, T−F and
S−F RPS, execution changes, keep switches by sign of G, saved runs, changed-only means with
denominators, pairing within start, start resampling within task, separate permutation spread,
no zero imputation and leave-one-start-out summaries are all specified. Keep-only attribution uses a
common executed set (§2 item 3, under its new name per B3). The RPS and index formulas match
`r1/c3/train/metrics.py` and `r1/c3/rules.py` (`norm.sf(z) = Φ(−z)`). **N5:** report F versus S execution
rates per task as a balance check. Under the triple rotation they share the cell's vector multiset,
but under the B2 rule they need not.

**(4) Budget pacing** — see B3.

**(5) Precision simulation — reproduces; the scale is plausible, the shape and scaling are not.** Both blocks
hash as reported (`166685fb…`, `ac221473…`) and their stdout is byte-identical (`27cfaac3…`,
`9f581703…`). The anchor's start SD of 0.09 agrees with released variance in scale: from the per-task
3-start extremes of the Kev-versus-T replay, the root-mean-square within-task start SD is 0.100. That
variance is almost entirely climate's (0.263; every other task ≤ 0.030). The stress test
([`precision_stress.out`](information_ablation_review_20261213/precision_stress.out), 10,000 studies each)
gives:

| Scenario | SD of mean | 3-start bootstrap: coverage / lower bound > 0 | Stratified t (pooled within-task variance, df 14): coverage / > 0 |
|---|---:|---:|---:|
| Design anchor, SD 0.09 | 0.0197 | 0.862 / 0.063 | 0.947 / 0.027 |
| Anchor rescaled to 4 matched rows per start (SD 0.132) | 0.0289 | 0.860 / 0.068 | 0.949 / 0.023 |
| Released Kev−T start values, centred plug-in | 0.0180 | 0.725 / 0.184 | 0.864 / 0.092 |
| Design tail (0.60 loss) | 0.0343 | 0.793 / 0.172 | 0.894 / 0.101 |
| Tail rescaled: one −7.79 loss over 4 matched rows (−1.95) | 0.0938 | 0.616 / 0.367 | 0.634 / 0.364 |

**N2:** a percentile bootstrap over three starts shrinks variance by 2/3. Show a stratified t interval
beside it. It restores nominal coverage under the Gaussian scenarios and narrows the empirical gap.
**N3:** the tail is understated. The design spreads the −7.79 loss over "13 opportunities", which the
text never derives, but the matched design leaves about 3–4 rows per start, where one such loss is
≈ −2 per start. With that rescaling a null study shows a positive lower bound 37% of the time, because
most 21-start samples contain no catastrophic row. The design already forbids superiority readings.
State this mechanism explicitly in "Reading the results": a favorable mean with no large F-only loss
in the sample is the expected null outcome.

**(6) Post-hoc A5−LADDER interval — correctly labelled; recomputed.** The design names the right
tables (hashes `85c28272…` and `81be8b5a…` verified), requires 18 complete pairs per task, identical
instance IDs, start hashes, mode and audit seeds, and labels the result post hoc, descriptive and
unadjusted with no new family. All checks pass: 126 pairs, 0 mismatches, and equal σ_node,
pre-declaration and noise pins in both files. The arm means reproduce the released values
(A5 0.6954, LADDER 0.7018, A2 0.4644, A0 0.5046). The task means reproduce the PLAN §1 column exactly.
Per the spec (PCG64 2026121313, 20,000 draws, task-major), from
[`posthoc_a5_ladder.out`](information_ablation_review_20261213/posthoc_a5_ladder.out):

| Task (18 paired starts) | A5 − LADDER (node SD) | 95% start bootstrap, post hoc, unadjusted |
|---|---:|---|
| Digits | −0.136 | [−0.611, +0.304] |
| Breast-w | −0.014 | [−0.042, +0.011] |
| Climate | +0.065 | [−0.492, +0.627] |
| Credit approval | −0.040 | [−0.229, +0.154] |
| Ionosphere | +0.101 | [+0.001, +0.277] |
| Sonar | +0.005 | [−0.298, +0.315] |
| Tabular | −0.026 | [−0.990, +0.970] (corrected 13 Dec re-check; 0.97049) |
| **Equal-task pooled** | **−0.006** | **[−0.187, +0.177]** |

One of eight unadjusted intervals excludes zero, which is consistent with chance; ionosphere has 6 of
18 zero differences. **N6:** the spec does not fix the generator call shape. A draw-major order gives
pooled [−0.188, +0.176], so the third decimal is not reproducible as written. Also add the paired t
interval used in the PLAN table (naive 126-start t: [−0.191, +0.178]). D.3a LADDER and D.3b A5 come
from different stages. That matches the registered A5−A2 practice, but state it.

**(7) Live donor substitution — consistent with §4A.** The bank is frozen W = 20 development histories
only, with no future, test, same-start or concurrent donors. The distribution-shift test (outside-support
fraction, standardized mean gap > 0.2) comes before interpretation. F versus M is primary, LADDER is the
secondary simple policy and T is the reference. Sidecar and training costs are counted. Cost
arithmetic checks: 17,920 calls × 11.56 s = 57.54 GPU-h; 8,960 forecasts = 2.49 GPU-h; clock pair
7.82 GPU-h; 6.56 GiB. **N7:** with 21 donor starts and at most 80 calls per campaign, the same bank rows
will be reused heavily. Pre-declare a maximum reuse share or report the minimum effective donor count
as a launch criterion. Under B1, live M also swaps history-conditioned vectors, so carry the
context-model check into the live outline. "A missing cell stops … the affected stage" mid-campaign
is informative stopping. Prefer a pre-launch held-out support check with a frozen fallback, such as
dropping the worker-half split, applied identically to F and M.

**(8) Uninformative outcomes and Level 2.** The design's list is good: no T improvement, coinciding
actions, switches without net benefit, one-start sign reversal, and fewer than four tasks or under 50%
retained. Add the N3 tail mechanism. Add a context component (B1) at least as large as F−S, read as
"no evidence of edit-specific information beyond history". The recommendation to approve only a
metadata inventory, with deferral as the alternative, is appropriate.

## Author decisions

1. **R1-B-ALIGNMENT-INVENTORY (Level 2).** Recommend approval only after the writer revises B1–B3 and
   a short re-check confirms the edits.
   > **Proposed reply (NOT yet given):** "Approve the §1 path, count and digest inventory, CPU only,
   > one CPU-hour threshold, no GPU, after the B1–B3 revisions are reviewed. Add per-row prompt
   > history-line counts and per-cell start counts. The matching rule (donor pool primary, triples
   > as sensitivity) and the context-only model are frozen before any count is returned. No scoring."
2. **Post-hoc D.3 A5−LADDER intervals (Level 2: whether to show them).** This review computed them
   from released tables, at no cost.
   > **Proposed reply (NOT yet given):** "Record the eight intervals in the PLAN §1 table as post hoc,
   > descriptive, unadjusted (pooled −0.006 [−0.187, +0.177]) once the writer's spec reproduces them
   > with the call shape fixed. No new family or equivalence claim."
3. **Run-matched Y(w) and rule-skip accounting for the tabular pacing question.**
   > **Proposed reply (NOT yet given):** "Add the post-hoc run-matched Y(w) and rule-skip and
   > duplicate counts to the D.3 descriptive appendix. Pacing attribution remains open pending the
   > live F-versus-M comparison."

No live intervention, scoring or collection is authorized by this review.

## Re-check 13 Dec

**Design v1.1:** branch `writer-20261213-11-ablation-design-v1-1`, tip `750bb50aad2ae55dcb3651dd6ef663319fd90bd9`.
Proposal SHA-256 `f538598b…6e8bd`, D.3 companion `20dcceb1…ae58e`. Report: `coord/writer` `b1495ea72`.

**Verdict: ACCEPT. B1–B3 are resolved and N1–N7 are addressed. Two minor items remain; neither blocks the inventory row.**

- **B1 resolved.** A frozen CPU context model X (k = min(20, n) nearest training neighbors on the 757 train
  rows, shrunk toward T with 10 pseudo-counts) uses pre-action state only: credits, calls, incumbent metric,
  gain since first valid, keeps, trials since keep, three latest increments, history length and an
  edit-masked dropped-line count. The current key, class, flags, candidate, prompt length and audit are
  excluded, and X must be invariant to the edit. Xᵈ uses **exactly the donor S uses**, under both the
  primary rule and the triple sensitivity. The reading rule is pre-declared: if the context loss is at
  least F−S, report no edit-specific evidence. X is honestly labelled a diagnostic that may miss full
  incumbent and history content, so it is adequate for the check §4A asks for.
- **B2 resolved.** The primary rule keeps every row in a cell with ≥2 starts, with weights 1/(K mⱼ),
  enumerated point estimates and seeded draws (PCG64 2026121315) whose call shape is specified. Triples
  are a sensitivity with their call shape fixed. Coverage of 179/165 versus 84/63 is quoted from this
  review's output. "Never change cells after inventory or switch the primary rule" is stated.
- **B3 resolved.** The replay is relabelled keep-only attribution ("cannot measure pacing"). The D.3
  companion, labelled post hoc and descriptive, gives rule and value skips, duplicates proposed and
  executed, calls, runs, calls per run, unused runs and caps by arm and task, with paired differences and
  run-matched Y(w) with missing counts. A0 duplicates are marked unmeasured. I independently recomputed
  every "All" and per-task spending row and every paired Y(w) row from the two released tables; all match
  ([`recheck_v11.out`](information_ablation_review_20261213/recheck_v11.out)).
- **Post-hoc numbers are used correctly** and labelled post hoc, descriptive and unadjusted. The
  writer's correction of my Tabular upper bound (0.97049 → 0.970, not 0.971) is right and is fixed above.
  Their paired t intervals reproduce (17 df per task; pooled −0.006 [−0.195, +0.183] at 119 df).
  The cap split and run-10 values match this review's outputs.
- **Frozen before counts.** The matching rule, the X features and fit, the donor draws, the seeds and the
  coverage flags are all fixed in the text. The inventory returns only anonymous count histograms and
  digests.
- **Scripts.** v1.1 has no inline Python blocks. It cites this review's scripts, and I reran those:
  `support_rules.out`, `precision_stress.out` and `posthoc_a5_ladder.out` are byte-identical
  (`717a7d07…`, `81d97c01…`, `8df90eb3…`).
- **N1–N7.** P.4 per-node counts are cited (N1). A stratified t interval sits beside the bootstrap (N2).
  The rescaled tail and its null-favourable mechanism are in "Reading the results" (N3). C leaves out the
  recipient's start (N4). F and S execution rates are reported (N5). The RNG call shape is fixed (N6).
  Live mode adds a held-out ≥2-start launch check, one global fallback (drop the worker-half split),
  reuse and share reporting, and the X shadow check (N7).

**Remaining (non-blocking).** (R1) X depends on an edit-masked dropped-line count that only a separately
authorized tokenizer replay can produce. If that count is unavailable, v1.1 makes the entire comparison
unavailable. Pre-declare a reduced X without that one feature, labelled as such, so the B1 check survives.
(R2) The live fallback (drop the worker-half split) is the writer's own choice and should be reviewed
with the live design, as v1.1 itself says.

**Author items.** All three §6 replies match this review's drafts in substance and are labelled
"Proposed reply (NOT yet given)". Item 1 is CPU only, ≤1 CPU-hour, no GPU, no scoring, frozen before
counts. Item 2 records the intervals after the task-major calculation is verified. Item 3 sends the
counts to the D.3 appendix and leaves attribution open. Shortest correct forms:

1. "Approve the §1 metadata inventory only: CPU, ≤1 CPU-hour, no GPU, no scoring; matching rule and
   context model frozen before counts."
2. "Record the eight A5 − LADDER intervals in PLAN §1 as post hoc, descriptive, unadjusted (pooled
   −0.006 [−0.187, +0.177]); no new family or equivalence claim."
3. "Add the post-hoc run-matched Y(w), skip, duplicate and calls-per-run counts to the D.3 appendix;
   pacing attribution stays open pending live F versus M."
