# Paper C core decision memo

Original task `local/20261201-01`, published base `18159038598e63eba4271f7300ca9aee4c78ae61`.
E2 readout update `local/20261203-03`, published base `6e2aa020ce5bff133695f36609474f1962dfa7a3`.
A/A restore update `local/20261205-03`, published base `aa777ba26a4083ca10ac9088342958546ef0817d`.
Paired-fork update `local/20261206-07`, published base `90af5ebaeeb07eec4d78360620827d8963a42b8e`.
The author adopted option 1 under R1-PAPERC-CORE-OPTION1. Measurements (a) and
(b), the E2 relevance pilot, the A/A restore check and the paired-fork
feasibility run are development evidence.

**`digits_mlp` passed the E2 development relevance check.** The guarded
first-acceptance readout motivated the pilot with a 0.800 σ_d median retained
increment and 0.137 σ_d frozen C1 regret. The completed a03 pilot meets the
declared relevance, stakes and coverage conditions. The separate A/A restore
attempt passed its declared 12-point fidelity check. Tabular and both OpenML
controls remain descriptive. The paired-fork feasibility run completed all
48 planned pairs. Natural action support and precision for the policy
contrast remain open. The next author decision is whether to develop a
support and precision design from the published development receipts.

## Measurement (a) — fresh audits of Sweep 1 incumbents

The published copy of the `20261130T1200Z-a02` sealed summary has SHA-256
`3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d`.
The original seal verified 506/506 files. All 496 planned configuration
audits completed with ten valid paired validation seeds each. The 4,960
executions cover 144 terminal-versus-start and 452 retained-edge comparisons,
with seed blocks and configurations reused across memory modes within a root
as declared. [Signed retry note](../../../docs/r1/authorizations/paperc_measure_a_20261130.md) ·
[Sealed summary copy](../../../docs/r1/reports/paperc_measure_a_a02_20261130/captures/seal_summary.json) ·
[Independent audit review](../../../docs/r1/reports/paperc_measure_a_a02_20261130/REVIEW.md)

Each edge increment and terminal gain is the mean of ten matched validation
differences. The table reports medians of those means. First keep, terminal gain
and recorded-minus-fresh are in raw validation units. The post-first kept
increment and frozen C1 regret are each divided by the node's `sigma_d`.
The recorded-minus-fresh column is the winner's-curse diagnostic. The stakes
floor uses the fresh post-first median ≥ 0.5 or C1 regret ≥ 0.1 in those
normalized units. This interpretation follows the pinned reducer and corrects
the units and retained-increment description above the table in the
[Compute record, §8.1](../../../docs/r1/reports/paperc_measure_a_a02_20261130/RECORD.md#81-paired-increments-and-terminal-gain-by-node-and-memory-mode).
[Pinned summary calculation](https://github.com/dowlingwong/Agent_paper_B/blob/c388646f6f5099690dfd634121c6a5acaf0e6a19/paperC/src/paperc/incumbent_audits.py#L155) ·
[Signed readout procedure](../PAPERC_MEASURE_A_RUNBOOK_20261127.md)

| Node | Memory | Terminal coverage | First keeps audited | Post-first keeps audited | Nonpositive post-first | First-keep median | Terminal median | Recorded minus fresh median | Kept increment / σ_d | C1 regret / σ_d | Floor |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| `digits_mlp` | `append_only_summary` | 18/18 | 18/18 | 108/108 | 0/108 | −0.265877 | +0.013788 | +0.001253 | +3.580167 | 0.137205 | Both |
| `digits_mlp` | `none` | 18/18 | 18/18 | 27/27 | 5/27 | +0.008496 | +0.014485 | +0.003622 | +0.589658 | 0.137205 | Both |
| `tabular_mlp` | `append_only_summary` | 18/18 | 18/18 | 104/104 | 2/104 | −0.127776 | −0.001098 | −0.001030 | +3.157485 | 0.017475 | Increment |
| `tabular_mlp` | `none` | 18/18 | 18/18 | 12/12 | 6/12 | +0.001370 | +0.000724 | +0.001776 | −0.155488 | 0.017475 | Below both |
| `openml_credit_approval` | `append_only_summary` | 18/18 | 18/18 | 31/31 | 18/31 | 0 | 0 | +0.001533 | −0.017651 | 0.031854 | Below both |
| `openml_credit_approval` | `none` | 18/18 | 18/18 | 1/1 | 0/1 | 0 | 0 | +0.002250 | +0.051236 | 0.031854 | Below both |
| `openml_ionosphere` | `append_only_summary` | 18/18 | 18/18 | 23/23 | 18/23 | 0 | −0.004334 | +0.011919 | −0.098634 | 0.036739 | Below both |
| `openml_ionosphere` | `none` | 18/18 | 18/18 | 2/2 | 2/2 | 0 | 0 | +0.016795 | −0.158908 | 0.036739 | Below both |

The sizeable subsequent increments on append-only digits and tabular follow
large negative median unconditional first keeps. Those edges measure the
stakes of the decisions along the observed trajectories. Guarded trajectories
in (b) test whether the same stakes are present when the first keep is
conditional. The archived and guarded runs differ in proposer, roots and
start setup. A comparison between the two readouts is descriptive.
OpenML is descriptive under the signed scope. The audit coverage includes
zero invalid seed runs. Discarded proposals are outside the retained-edge
audit.

## Measurement (b) — guarded first acceptance

The `20261130T1235Z-a02` readout covers all twelve signed roots, with six
per node, append-only summary memory and `gemma4_31b` with thinking off.
The campaign's seed-specific start evaluation sets the initial incumbent.
Trial one is counted over every signed root. Both terminal gain and retained
increments use the mean of ten matched fresh-seed validation differences
for each comparison. The table gives the median of the six terminal
means and the pooled median across all retained edges per node, including
trial one when kept, as specified by the signed C(b) reducer. Coverage
counts ten fresh executions per distinct start or retained configuration
per root. The separate campaign-seed starts are outside this denominator.
[Signed reissue](../../../docs/r1/authorizations/paperc_measure_b_20261127.md) ·
[Pinned C(b) reducer](https://github.com/dowlingwong/Agent_paper_B/blob/9f8edcc12a313fba89b58c31ead4b6b34982ff72/paperC/src/paperc/guarded_first_accept.py#L243) ·
[Accepted sealed readout transfer](../../../docs/r1/reports/paperc_b_readout_20261201/RECEIPT.md)

| Node | Trial one kept | Paired terminal gain median (raw) | Retained edges audited | Retained increment median (raw) | Increment / σ_d | C1 regret / σ_d | Fresh audit coverage | Stakes floor |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `digits_mlp` | 6/6 (100%) | +0.013649 | 17/17 | +0.005292 | +0.800248 | 0.137205 | 230/230 | Both |
| `tabular_mlp` | 5/6 (83.3%) | +0.004138 | 40/40 | +0.000261 | +0.073356 | 0.017475 | 460/460 | Below both |

Tabular root 62010 discarded trial one. All twelve terminal comparisons
have ten paired seeds. Both nodes have zero invalid and zero missing audits.
The successful `62000` re-attempt is included and the failed lost-forward
attempt stays preserved outside the readout. A positive terminal median on
tabular can coexist with small typical keep increments. Digits' six trial-one
keeps are decisions against the measured start, with no unconditional first
keep. Six development roots per node give a stakes screen. The separate a03
pilot measures relevance prevalence on digits. Sequential-policy gain and
achievable precision remain open.

All 12 result receipts match the signed root and seed roster, paper pin,
bound spec and frozen C1 basis. The spec binds the harness pin. The transferred
result hashes match the accepted coverage receipt, and the per-root archive
hashes match the 14-entry source manifest. Coverage derives from the sealed
journals through Compute's reviewed transfer.
[Coverage derivation and file manifest](../../../docs/r1/reports/paperc_b_readout_20261201/RECEIPT.md#method-exact)

| Bound input | SHA-256 |
|---|---|
| C(a) signed retry note | `ea4a64564c756507417e2a21cf1f080ad7ce045fd6b2857f71b1c25ec0119e73` |
| C(a) published sealed summary | `3fe8cb4f96c2e4541856de2a75fff8fd93dd1d009cfc963a1d285b7aa780585d` |
| C(b) signed reissue note | `e4a3e2b6aa45cec5aef8d120af23da0b7d1d28d18545570d217103aabdaf4c7d` |
| C(b) reissue spec | `355758cc57de8fa7f353caa2302a8f977a43c39ebaed7890600cf1fc112a490f` |
| C(b) source seal manifest | `a1d1bcfdda1c28b7fe6b99fefe597223af27b2815bb42544047e6590b08011b0` |
| C(b) coverage receipt JSON | `90aed667554200a65f24b449f3af8a75019948ba5a08493968ab7013d1f606df` |
| C(b) completed root 62000 tar | `533f2811c642c5cb68f72fb46fdaad82f7c9dc7498140ebc69c7627090063138` |
| Frozen C1 summary | `3d12ce058c584d862b683bf9e0c79b8c1f7609343c7b62b839c00c4a83c34310` |

## E2 development relevance pilot — completed a03 readout

Under R1-PAPERC-E2-STAGE-A and R1-PAPERC-E2-A03-LAUNCH, attempt
`20261201T1430Z-a03` completed all 60 registered `digits_mlp` roots at the
single declared start with SPT-1 E2 at `h = 0`. The runner exited successfully,
the 749-file seal verified, and the published frozen disposition is
**`relevance pass`** with complete coverage. All 60 roots reached the
per-root candidate-run cap. There were 1,200 manager calls and 3,880 CPU
executions (1,200 candidate runs, 2,620 audit runs and 60 starts). The a03
aggregate caps of 4,386 calls and 12,515 CPU executions did not bind.
[Signed a03 note](../../../docs/r1/authorizations/paperc_digits_e2_pilot_a03_20261202.md) ·
[Accepted result record](../../../docs/r1/reports/e2_a03_result_20261203/RECORD.md)

The frozen readout covers 1,200 eligible decisions across 60 campaign
clusters, with zero missing forecasts and zero roots without an eligible
decision. The primary 0.5 σ_node band clears both declared thresholds: at
least 10% of eligible decisions and a 95% campaign-cluster lower bound of at
least 5%. The other two bands are sensitivities.

| Band around `h = 0` | Eligible decisions in band | Share | 95% campaign-cluster interval |
|---|---:|---:|---:|
| 0.25 σ_node | 722/1,200 | 60.17% | [56.82%, 63.42%] |
| **0.5 σ_node** | **889/1,200** | **74.08%** | **[71.18%, 76.79%]** |
| 1.0 σ_node | 1,076/1,200 | 89.67% | [87.47%, 91.51%] |

Stakes coverage was 202/202 retained edges, using ten paired fresh validation
seeds per comparison. The median retained increment was 0.54756 σ_d (95%
campaign-cluster bootstrap interval [0.46332, 0.61074], 9,999 draws across the
60-root frame). The stakes rule is satisfied: the median reaches 0.5 σ_d and
the frozen C1 regret of 0.137205 σ_d also reaches 0.1 σ_d. The post-first-only
median of 0.33697 σ_d is the declared sensitivity.
[Frozen summary](../../../docs/r1/reports/e2_a03_result_20261203/captures/summary.json) ·
[Stage design, §1](../PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#1-pilot-setting-and-relevance-decision)

The stopped a01 and a02 attempts are preserved as separate records. The a03
relevance estimate uses a03 roots exclusively. Charges from the earlier
attempts still count toward the stage ceiling and determined the remaining
a03 allowance. [a01 STOP record](../../../docs/r1/reports/paperc_digits_e2_pilot_20261201/STOP_RECORD.md) ·
[a02 STOP report](https://github.com/dowlingwong/Agent_paper_B/blob/5cc8384ee/reports/20261202-25-e2-a02-stop.md)

| Bound a03 input | SHA-256 |
|---|---|
| Signed launch note | `11124e32256d11530686fba75120a36cd591ff0dd8ca3274067a05b245b43ec7` |
| Spec bound by the signed note | `4faa25a334879d9be9bd733b76c7d37b0499b1dac2cd6242685a6dfed4a4a088` |
| Published seal receipt | `a791b84bbd3c4ca64e6be25ab603fc0a8a42ea7d073c5b5e8e8561578bb7c670` |
| Published frozen summary | `f5f0bf86491980b72040a3fb0edce2de14f59e4e7f4691023c5f0cc9f0919045` |

The a03 result satisfies the relevance prerequisite. R1-PAPERC-AA-REFERENCE-A
authorized a separate fresh reference cohort because a03 retained no
pre-decision snapshots. [Stage design, §§2–5](../PAPERC_DIGITS_E2_STAGE_DRAFT_20261201.md#2-conditional-paired-fork-feasibility)

## E2 A/A restore — completed development fidelity check

The published result for `20261204T0000Z-aa01` on deepthought2 is **PASS
12/12** under R1-PAPERC-AA-REFERENCE-A and R1-PAPERC-AA-RESTORE-LAUNCH. All
12 fresh `digits_mlp` reference roots and their 12 selected same-action
restores completed. The declared parity includes edit, action, keep decision,
budget and next-incumbent sequence, with bitwise key-metric parity on the
pinned CPU layout. The driver exited 0 without STOP, DEFER or FIDELITY_STOP.
The final seal was written at 19:03 UTC on 5 December. The published record
identifies 3,266 final-seal entries and 57 verified repository captures.
[Signed launch note](../../../docs/r1/authorizations/paperc_digits_e2_aa_restore_20261204.md) ·
[Published result and verified seal](../../../docs/r1/reports/paperc_aa_restore_20261205/SEALED_RESULT.md) ·
[Result re-check at 269ef1be](../../../docs/r1/reviews/PAPERC_AA_RESTORE_RESULT_REVIEW_20261205.md)

| Phase | Manager calls | CPU executions |
|---|---:|---:|
| 12 references, including measured starts | 240 | 252 |
| 12 restored continuations | 110 | 110 |
| **Total** | **350** | **362** |
| Signed aggregate ceiling | 1,920 | 492 |

The references used their full 252-CPU phase allowance, including 12 measured
starts. At point `54070:20` both branches of the same-action parity check
were already at the candidate-run cap. The restored continuation had zero
remaining candidate budget and dispatched no manager calls or worker runs.
It contributes restore-only coverage to the declared PASS. Eleven
continuations exercised suffix dispatch. Every reference ended at
`candidate_run_cap` after 20 candidate runs and 20 manager calls. The cohort
exercised neither proposal revisions nor the manager-call cap.
[Independent review, m1 and m2](../../../docs/r1/reviews/PAPERC_DIGITS_E2_AA_RESULT_REVIEW_20261205.md)

| Bound A/A input or record | SHA-256 |
|---|---|
| Signed launch note | `73cb4434afe0ec9669ce9295e2337d9238526f9251afeada4e876ed14370b4f2` |
| Bound spec | `b6985e0db0810c2d53983956ebd48c4feebcd8665a351cdd483d23437b6dd687` |
| Published copy of final seal receipt | `a39abd4448267735ffa1afbaea3c78ab76da516ca705ec93cbf140698b827081` |
| Published copy of stage summary | `532337db3a151d956e7f84ff7d61743bb1cc855661c0e166eeb351cfc26d0f4d` |

The relevance and same-action restore prerequisites were met within their
declared development scopes. The separate signed paired-fork run below
checked opposite-action restore, continuation and audit joins.
[Paired-fork decision draft](../PAPERC_DIGITS_E2_PAIRED_FORK_DECISION_DRAFT_20261205.md) ·
[Governing PLAN rows](../../../docs/r1/PLAN.md#10-open-decisions)

## E2 paired forks — completed development feasibility check

Attempt `20261205T0000Z-fork01` on deepthought2 completed under
R1-PAPERC-E2-FORK-LAUNCH. All 24 references and 48 paired continuations
completed. Two matched replicates compare keep and discard at each
of 24 selected points with ten joint fresh audit seeds. Selection used
one uniformly sampled trial per root (`p_select = 1/20` and weight 20).
The review confirms 7,320/7,320 seal entries and no missing pairs,
imbalanced truncation or cursor divergence. Each of the 96 continuations
reached the candidate-run cap. The run exercises the two restored
actions and the audit join at this configuration.
[Published result](../../../docs/r1/reports/paperc_digits_e2_fork_20261206/RESULT.md) ·
[Independent result review](../../../docs/r1/reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md)

| Quantity, in raw validation-score units | Grand mean | Between-root variance of replicate means | Mean within-point replicate variance |
|---|---:|---:|---:|
| Terminal keep minus discard, `q` | 0.001114 | 5.330e-6 | 1.014e-5 |
| Audited immediate candidate minus incumbent | 0.000168 | 7.242e-5 | 1.534e-6 |
| Continuation residual, `d = q - immediate` | 0.000946 | 5.572e-5 | 1.117e-5 |

These are development summaries of forced actions under the fixed
N0/default continuation. The Q1 estimand compares frozen policies'
fresh-seed terminal gains over paired campaigns. Use that estimand for
the power and margin calculation.

At the selected points the reference behavior chose discard 23 times
and keep once. The `[keep, remaining budget > half]` stratum is empty.
Completed replicate pairs by reference action and budget stratum are
28 `[discard, ≤ half]`, 18 `[discard, > half]`, 2 `[keep, ≤ half]` and
0 `[keep, > half]`. The forced branches supply opposite-action outcomes
for feasibility. Count only the reference behavior for natural support
and apply the existing per-action/per-stratum and FQE ESS requirements
to the eventual design. In 10/48 replicates the terminal arms tied on
all ten fresh seeds, including one pair with identical config bytes.
Candidate and incumbent tied in the immediate audit in 12/48 replicates.
The reference candidate tied the incumbent at 15/24 selected points.
Carry the full tie mass and the empty or sparse strata into precision
planning. The repeated-bad proposal rate is 0.908 as the unweighted
mean of 96 branch rates and 816/908 = 0.899 when pooled over suffix
trials.
[Independent review, findings 1 and 2 and wording note](../../../docs/r1/reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md#findings)

The attempt consumed 1,388/9,600 manager calls and 2,822/4,344 CPU
executions (14.5% and 65.0%). The proposer card was held for 3.19
L40S-hours, about 5.8% of the roughly 55-hour plan. That plan priced the
full ceilings using 7 seconds per call and 30 seconds per CPU execution.
The review observed CPU executions of roughly 1 second, with 14.48
seconds for 14 runs in its example. At that rough rate the actual CPU
count represents about 0.78 serial worker-hours. Use the observed terms
as planning inputs specific to this node and workload. The final host
logs available in git contain excerpts. The reported phase times and
continuous route status depend in part on Compute's record.
[Signed cost plan](../../../docs/r1/authorizations/paperc_digits_e2_fork_20261205.md) ·
[Cost and retained-log review](../../../docs/r1/reviews/PAPERC_DIGITS_E2_FORK_RESULT_REVIEW_20261206.md#findings)

| Binding | SHA-256 |
|---|---|
| Signed launch note | `93142c61a98fe4e6d346e566a369e1eedec84fcdf125755ac46443d8ca8d86af` |
| Spec | `ec2fb159a5ce877e6c3c83be0636d6d65520b3ecb6e88eb2b15177826fe95026` |
| Final seal receipt | `f16b7f12b04336780dc695997f5af93217d7d8c47f299437e9f0c290d800d835` |
| Paired readout | `c73dc4c70cfa4929eae1738b60e8fd5e55003cee02771ce8da46eaf7c3245953` |

### Next author decision

1. **Prepare a digits-only support and precision design (recommended).**
   Use only the published development summaries to draft a reviewed
   behavior or randomized support protocol, paired-power simulation,
   achievable cost range and exact stop conditions. Distinguish natural,
   randomized and forced counts. Name the observation unit and whether a
   sparse stratum requires a predeclared narrower target population or
   an independently authorized support stage. Show power and precision
   over plausible effect sizes, the existing `δ_digits = 0.002` margin
   and the equivalence power requirement. Use alternative scenarios for
   tie mass, continuation variance and pairing. This keeps the Q1 design
   moving while the Qwen4 and T1 Paper B lanes retain priority. A new
   collection stage needs a separately reviewed authorization. Reply
   `Paper C paired forks next: A — design support and precision only`.
2. **Close the real-node lane at feasibility for this round.** Preserve
   these receipts and pursue the existing synthetic mechanism questions
   from the approved development scope. This defers a Q1 comparison
   until a new support and precision case is ready. Reply
   `Paper C paired forks next: B — retain feasibility, defer real-node Q1`.

Either choice leaves the current signed record, data boundaries and
test-seed restrictions in force. This memo proposes no launch, no
confirmatory roster and no change to the RL go/no-go.

## Decision options considered on 1 Dec

1. **Digits-only E2 development, with a conditional Q1 path (recommended).**
   Advance digits to the SPT-1 E2 relevance check around the declared
   `h = 0`. The point estimate for eligible decisions within 0.5 σ_node
   must reach 10% and the 95% campaign-cluster interval lower bound must
   reach 5%, with the declared 0.25 and 1.0 σ_node sensitivity readings.
   The guarded development screen supports advancing digits. Compute the
   relevance shares and retained increment on SPT-1 pick campaigns, using
   the C(a) fresh-audit method for the increment and the frozen C1 regret
   for the second criterion. If threshold coverage is too imprecise,
   record relevance as unevaluated. Keep tabular and OpenML descriptive.
2. **Defer the confirmatory real-node track.** Carry the C(a)/(b) readouts
   and E-SYN mechanism controls forward as development. Choose this if
   digits fails relevance or a feasible design cannot support restore,
   action coverage and the target precision.
3. **Revisit a second real node in a separately approved development
   stage.** Tabular may inform design, given its archived append-only
   increments, but the guarded readout is below both signed stakes
   thresholds. A future confirmatory proposal would need a new reviewed
   basis for node eligibility. Keep this option out of the immediate
   evidence path.

## Proposed conditions for the next stage

- **Primary comparison.** Predeclare the strongest eligible frozen
  sequential controller against a budget-aware one-step controller under
  matched information, immediate forecasts, legal actions, proposer and
  worker-run and manager-call caps. Price remaining runs and calls in the
  one-step reference using the exogenous proposal model. Use paired
  campaign instances and fresh-independent terminal audits of both the
  start and final incumbent (K = 10 on T0). The estimand is the difference
  in raw terminal-versus-start audited gain. Retain the tuned static rule
  as a reference. Use the proposer of record, with thinking off.
- **Action and support scope.** Start by designing E2 keep/discard forks with
  both choices restored from the same declared snapshot and their
  continuations observed. Include candidate re-measurement or incumbent
  re-audit as controlled interventions only once their actions, charges,
  restore fidelity and support are reviewed for both policies. Specify the
  shared final-selection rule in the pre-declaration and defer a separate
  controlled final-selection contrast until it has a support design.
  Retain the signed campaign-level restore and OPE guards. The existing
  E2-only keep/discard design uses four state strata, at least 30 training
  observations per action in each applicable stratum and FQE ESS ≥ 200
  per candidate. Confirm support for each added action before extending
  the estimand. Keep E1 outside the immediate core. Reopen it only with a
  per-proposal forecast, declared price with `0.3 ≤ price/V* ≤ 3` and
  passing E1 relevance. Keep Q3 conditional on its existing SPT-1 RL
  go/no-go and separate fresh-test comparison.
- **Magnitude, budget and test split.** The existing raw paired terminal
  margin is δ_n = max(0.002, 0.25 s̃_n). The frozen C1 all-edit paired
  scales are 0.006613 for digits and 0.001933 for descriptive tabular,
  giving 0.002 for either node under the existing rule. Fix the affordable
  paired sample size and per-campaign W and N in a reviewed pre-declaration
  after the SPT-1 cost and full-pipeline power simulation. Apply the
  existing equivalence rule, including the 0.80 power floor at zero
  effect for an equivalence claim. Bind disjoint development and test seed
  blocks, exclude the C(a)/(b) blocks and Paper B D.3 seeds from the test,
  and freeze comparator choice before the authorized test read.
- **GPU boundary.** Keep E-INT at its recorded calibration disposition
  (`cap-sensitive unreplicated`). Keep GPU/T1 census evidence descriptive
  unless a later author decision approves a reviewed GPU design, margins
  and resources. Preserve Paper B's compute priority.

The author adopted option 1, approved the relevance pilot under
R1-PAPERC-E2-STAGE-A and signed the separate A/A launch under
R1-PAPERC-AA-RESTORE-LAUNCH. The completed development readouts are recorded
above. The later R1-PAPERC-E2-FORK-LAUNCH authorized the completed
feasibility run. The next decision is the design-or-defer choice above.
[Binding PLAN §10 rows](../../../docs/r1/PLAN.md#10-open-decisions) ·
[Paper C plan](../../../canon/PAPER_C_PLAN.md) ·
[Runbook and stage approval](../../../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#6-final-handoff-before-the-next-evidence-runbook)
