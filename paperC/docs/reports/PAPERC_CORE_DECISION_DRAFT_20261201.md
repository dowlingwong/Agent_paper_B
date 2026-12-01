# Paper C core decision memo

Task `local/20261201-01`. Published base `18159038598e63eba4271f7300ca9aee4c78ae61`.
Recommendation for the author's decision under R1-PAPERC-CORE. The two
measurements are development evidence.

**Advance `digits_mlp` to an E2 development relevance check.** With guarded
first acceptance, digits clears both stakes criteria (0.800 σ_d retained
increment and 0.137 σ_d C1 regret). Tabular is below both (0.073 and
0.017 σ_d) and should remain descriptive. Keep both OpenML controls
descriptive. Make any confirmatory Q1 roster conditional on the separate
relevance, support, restore, cost and precision checks below.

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
keep. Six development roots per node give a stakes screen. The relevance
prevalence, sequential-policy gain and achievable precision are still open.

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

## Decision options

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

**Requested author decision.** Adopt option 1 as the scope for the next
reviewed development design, including the proposed E2 intervention and
support boundary. The coordinator and Design can then commission the
SPT-1 relevance, restore, support and precision plan with fixed budget and
seed bindings. A signed stage declaration would govern any new collection.
[Binding PLAN §10 rows](../../../docs/r1/PLAN.md#10-open-decisions) ·
[Paper C plan](../../../canon/PAPER_C_PLAN.md) ·
[Runbook and stage approval](../../../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#6-final-handoff-before-the-next-evidence-runbook)
