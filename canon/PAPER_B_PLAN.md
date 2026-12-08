# Paper B (route R1): the plan as it stands

**Evidence as of 8 December 2026.** D.3a has released its paired campaign results. A3 and the full A5
family are frozen. The offline gate is unread and the D.3b production effect is pending. See §3 for
the evidence by track. [PLAN §10](../docs/r1/PLAN.md#10-open-decisions) and the published launch notes
govern execution. The [live queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md)
records subsequent decisions.

## 1. Question and claims (R1-ALIGN-OUTCOME)

**Question.** At a matched worker-run budget and LLM-call cap, which control decisions of a governed autoresearch loop
raise the fresh-seed audited gain of a campaign, and by how much?

| Claim | Content | Evidence |
|---|---|---|
| Loop (headline) | Rule and learned control against the default loop at matched budget; what de-duplication, noise-aware decisions and a learned forecast each buy | Closed loop D.3 on T0: D.3a rule arms, D.3b learned arms (always run), D.3c on three T1 nodes (descriptive) |
| C3 offline | Whether a learned per-proposal forecast improves one-step decisions on logged proposals against A2 | The preregistered gate, read once (R1-SWEEP2-PREREG, gate v3.1) |
| C1 | Control errors of the default keep rule: false keeps, missed keeps, the winner's curse, wasted runs. Supporting, not a first measurement (R1-C1-POSITION) | Fresh-seed audits of sweeps 1 and 2 |
| C2 | The one-step rule under noise for a ledger-dependent proposer, and the conditions under which it is globally optimal | Main-text statements pass the independent proof check and the coordinator's spot check (R1-PROOF-POLICY) |

Report the offline gate and both D.3 contrast families whatever they show. The declared outcome readings are in
[frozen D.3 rev 7, §7.4](../docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md). No multi-step claim is
made; that is Paper C. Wording rules: the learned object is a forecaster, the policy is a derived rule, the term "RL"
is not used (R1-BX-D9).

### December development results and controller choice

Use the task-specific training-label distribution as a main-text benchmark for edit-level prediction.
Sweep 1 (Qwen2.5-Coder-7B-Instruct proposals) supplies the Phase 1 before/after SFT comparison.
Sweep 2 (Gemma 4 31B-it proposals) asks whether those frozen forecasters distinguish edits better
than a task mean under a change of proposer. Show the common 124-edit comparison and the post-hoc
181-edit coverage check with their denominators. Use the existing A2 comparator for the preregistered gate.

Retain Gemma 4 31B-it as proposer and direct SFT on measured labels for Kev. On eight paired CIFAR-10
starts Gemma led Qwen4 by 5.29 accuracy points on average. Adding Qwen4 soft targets to Kev-0.8B gave
a dev RPS change of −0.000104 (95% interval −0.000688 to +0.000471) across three training seeds.
The [three-experiment report](../docs/r1/reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md)
records the comparison. The [runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#development-follow-up-on-the-three-experiments)
specifies the signed direction and one-step value of decisions that differ, and a development-only
intervention for the CIFAR-10 diff interface.

On the 124 common Sweep 2 dev edits, pooled RPS was 0.0231 for the task training mean and
0.0285 for Kev-4B (lower is better). Across 181 edits from 21 starts, substituting Kev-4B for the task mean changed
23 execute/skip decisions and 24 keep decisions among the 158 edits both would run. Kev used 21 fewer
runs, with a priced one-step utility difference of −0.0336 per edit (pooled 95% paired start-bootstrap
interval [−0.1035, +0.0084]). One Kev-only run contributed much of the loss. This development
comparison uses the task mean; the preregistered gate uses A2. A saved run has a fixed price in the
offline score; in D.3 the controller can spend it on a later proposal.
[Decision-value readout](../docs/r1/reports/kev_decision_value_20261207/REPORT.md)

### Selection bias and budget accounting

Repeated selection on noisy feedback can inflate the search score of the final incumbent. Extra test-time
compute can also account for part of an apparent improvement. In the manuscript, connect these mechanisms to
the independent terminal audit and matched worker-run and LLM-call caps. Cite the primary empirical studies
[The Winner's Curse in LLM Self-Improvement Loops](https://arxiv.org/abs/2610.09239) and
[Harness-Delta Attribution](https://arxiv.org/abs/2610.22466).

Use the signed D.3 secondary curve `Y(w)` to describe audited progress at 5, 10, 15 and 20 charged runs under
the deployed caps. Report how many campaigns reached each checkpoint and apply the declared missingness rule.
A separate development experiment with independently assigned run caps would estimate how changing the cap
affects decisions and terminal gain. The [runbook's follow-up designs](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#8-development-follow-ups)
record this option and a search-versus-audit diagnostic.

As an appendix illustration of why B audits the selected incumbent, cite Paper C's published
[measurement (a), by node and memory mode](../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md#measurement-a--fresh-audits-of-sweep-1-incumbents).
The development audit reconstructed all 18 historical roots per task in both memory modes on four
tasks, spanning B's P3 train, dev and test assignments. Each root had ten new paired validation seeds
shared across modes. B's own B.2 label and evaluation blocks stayed sealed during this audit. Its
separate Sweep 1 release contains 593 train and 276 dev labels and zero evaluation values.
The audit measured 144 terminal-versus-start differences and 452 retained edits. Removing one
unconditional first keep per campaign leaves 308 recorded-versus-fresh comparisons. On digits with
summary memory, the median recorded-minus-fresh increment was +0.001253 over 108 subsequent keeps
from 18 roots. On tabular MLP with the same memory mode it was −0.001030 over 104. Report counts
by task and memory mode. These selected trajectories give no estimate of missed improvements among
discarded edits or of the effect of replacing the controller.

### When one-step decisions suffice

Use two panels from Paper C's [finite verification experiment](../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
after B's fixed-price theorem. In the NF/NI control the four-run cap never bound and the signal was
uninformative. The theorem establishes one-step optimality. With shared tie-breaking, both implementations
made the same decisions on all 32 paired seeds at each price (1/16 and 1/8).
In the hard-cap example both controllers have the same available actions, initial information, three
run credits and three calls. Spending one run on a 3/4-accurate signal about the later target can
displace an evaluation. An early signal also changes what the controller knows when it chooses again.
The one-step rule passes on verification and earns 3/8. With delivery before D, the planner buys the
signal and earns 9/16. With delivery after E, both pass and earn 3/8. This timing effect is exact
in the finite model. Paper C reports the full sensitivity sweep and develops the real-task comparison.

### What this evidence establishes for Paper C

The exact reduction in C2 gives Paper C its one-step reference. D.3 tests the value of deploying one-step
control under a matched hard budget. Paper C tests the value of modeling how current actions change the
remaining search. A3 and A5 forecast the immediate audited increment. Supervised fine-tuning or a stronger
teacher can improve that forecast and are implementation choices. An offline gate pass, a D.3 win, and
offline–online agreement each answer their own question.

The two T0 sweeps provide proposals, ledgers and fresh-seed audit labels for current-candidate increments.
They support immediate forecasting, an audit-based one-step reference, and diagnostics of predictive
history or near-threshold decisions. Paper C needs newly observed continuations from alternative actions
to estimate their downstream effects. Its [plan](PAPER_C_PLAN.md) specifies that contrast and the handover.

The [next-phase runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) sets the writing and
compute handoffs for these comparisons.

## 2. Design

| Part | Content | Rows |
|---|---|---|
| T0 | Eight CPU nodes, single-parameter edits; seven in the primary set, `openml_wdbc` a sensitivity row. Two sweeps (7B manager; `gemma4_31b` thinking off), 18 instances per node, W = 20 | R1-MAIN-PROPOSER, PRE-WDBC |
| T1 | Eight GPU nodes from MLAgentBench, MLGym and autoresearch, with code-level diffs and 12 instances per node. Eligible expansion nodes join G.5 through an addendum after G.1b determinism PASS. For the expansion, the MLGym nodes enter the arms and primary gate and the 1GC nodes are reported separately. | R1-T1-D21-SCOPE, R1-STEP-ORDER, R1-G5-S9 |
| Arms | A0 default; A1 index policy; A2 A1 + rule layer; A3 tabular forecaster; A4 LLM self-assessment (staged under R1-A4-STAGED-FREEZE); A5 fine-tuned small LM; A6 after the gate only | R1-C3 (ladder), R1-ARMS-DECISIONS |
| Offline gate | A3 and A5 against A2: IQM of gap closed and probability of improvement, Holm; split 1/3 : 1/6 : 1/2; price 0.1 σ_node; simulated power 0.36 at effect 0.3 (0.26 for T1 × 6) | R1-BX-D8-V3-A/B, R1-BX-D8-CONFIRM-V31 |
| D.3a | T0, seven nodes × 18 new instances, W = 20, 80 LLM calls; arms A0, A0R, A1, A2, FIXR3, EGATE, LADDER; Y = audited final-vs-start gain / σ_node, K = 10 | R1-D3-MIN, R1-MINSUB-CHOICES (4), R1-D3-DECOMP |
| D.3b | A3, A5 as frozen, on D.3a's instances; contrasts against A2, A0 and A5 − A3; not conditional on the gate | R1-D3B-UNCONDITIONAL |
| D.3c | T1 pilot nodes `mlab_cifar10`, `mlgym_fmnist`, `mlgym_breakout_minatar`; A0, A2, A3, A5; descriptive | R1-D3-ORDER |
| Secondary outcomes | Budget curve Y(w), compute per campaign, runs-to-match, mechanism counts, offline–online agreement, learning by tier | R1-D3-OUTCOMES2 |
| Reference rows | Random search with de-duplication and SMAC3 as the proposer on T0 | R1-D3-HPO-REF |

Cut from the submission (R1-SUBMISSION-CUTS): tier T2, the API proposer, arm R-B, the aggregation round, the
debiased-memory A/B, the information-matched TabPFN comparison. Optional work enters if it is complete and reviewed
when the four required parts are, and never delays them (R1-STEP-ORDER).

## 3. State by track

| Track | Released evidence at 8 December | Next scientific readout |
|---|---|---|
| T0 labels and forecasting | Both sweeps audited; train/dev counts are 593/276 (Sweep 1) and 850/422 (Sweep 2). The December development comparisons are in §1. | Report prediction and priced decision utility with their own denominators. |
| T1 labels | The [train/dev release](../docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md) contains 703 rows (487 train, 216 dev) under the signed negative-infinity rule. | Evaluation release follows its own authorization. |
| Arms and offline gate | A3 and the A5 family are frozen. The preregistered gate remains unread. | Complete the staged freeze and signed release sequence in §4, step 5, before the single B.7 read. |
| D.3a rule campaigns | Seven arms × 126 matched instances = 882 campaigns. A2 − A0 was −0.040 σ_node [−0.183, +0.103]; A2 − A0R was −0.033 [−0.167, +0.101] (unadjusted 95% intervals). Holm rejected none of eight contrasts. | Report the estimates and their uncertainty. This comparison did not establish equivalence. Carry the [coverage limits](../docs/r1/reports/D3A_MECHANISM_COVERAGE_20261201.md) with the mechanism counts. FIXR3 and EGATE lack per-call token records in D.3a. Their zero entries denote missing usage. The nominal FIXR3 − A0 and EGATE − A0 intervals exclude zero before multiplicity adjustment. |
| D.3b learned arms | All nine synthetic engineering smoke cases passed. The [signed launch note](https://github.com/dowlingwong/Agent_paper_B/blob/32ab2707e72246fc93a572c2fa6cd60645d4a249/docs/r1/authorizations/d3b_20261208.md) covers 252 A3/A5 campaigns on seven T0 nodes in 14 chunks, with 20 runs and 80 calls per campaign. A6 is outside this launch. | R1-D3B-LAUNCH and R1-D3B-TERMINAL-AUDIT cover production and the terminal audit independently of B.7. The campaign effect awaits the audited analysis. D.3c and HPO-REF have separate launch paths. |
| Manuscript | The reviewed main draft includes D.3a and the development forecast table. | Fill C1, gate and remaining campaign estimates from their respective releases. Keep proof checks under R1-PROOF-POLICY. |

Sources: [D.3a analysis record](../docs/r1/reports/d3a_analysis_20261201/RECORD.md),
[8 December Writer checkpoint](https://github.com/dowlingwong/Agent_paper_B/blob/fa216e66c/reports/20261208-writer-round-d3b-launch-review-e1d113b7.md).

## 4. Order of steps (R1-STEP-ORDER)

No calendar date decides anything. A step starts when the steps it depends on are complete and reviewed; no step is
cut, shortened or reordered to meet a date.

The sequence below records the dependencies; §3 gives completion status.

**To the gate**

1. Complete and seal expansion G.1b. A node with determinism PASS joins G.5 through an addendum under S9.
2. Review the sd-matched G.5 assembly and finish the note checks. Publish the signed authorization and collect the labels.
3. Complete the Ada P.4 probe, sign the phase-1 note and run training. Prepare the probe in parallel with G.5.
4. After labels complete for the T1 set, publish the train/dev release. Apply the reviewed target consumers to
   SFT, training and fitting as appropriate.
5. A3 and the full A5 family are frozen. Before releasing test labels or evaluation values:
   - Obtain A4's own amendment and authorization and freeze it in a supplementary record, or record its final omission.
   - Bind the reviewed units 3–5 by a CONFIRM author row or disclose their omissions. Commit the unit 5
     label-free chain check before the release row under the [post-freeze amendment](../docs/r1/authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md).
   - Obtain the separately signed test/evaluation release row. If A4 is included, bind both freeze-record SHA-256
     digests in that row. The pinned `release.py` checks one record. Verify the supplementary digest against the signed row.
   - Release the authorized split, satisfy the proof/read conditions and perform the single B.7 read.

**To the closed loop** (beside 1 to 5)

6. Merge the reviewed screening fix, repeat the smoke, obtain the launch signature and run the screening measurement.
7. Complete the reviewed G2 constants and verify-seed check, then use the frozen D.3 declaration (rev 7 for both D.3a and D.3b).
8. Finish the runner and audit. Check an ETP L40S or TOpAS A100 through HTCondor in parallel with implementation,
   then run the per-arm smoke on a matched GPU layout.
9. Launch D.3a under its authorization and D.3b under its authorization after arms freeze, whatever the gate verdict.
   D.3c may enter after G.5 and arms freeze under its own approved design and authorization.

**To the paper**
10. Use the released B.7 result from step 5 and the separately audited campaign outcomes to fill the manuscript. The submission version is complete
    when parts (1) to (4) of R1-SUBMISSION-MIN are. It goes to ICML 2027 (abstract 14 Jan, full paper 22 Jan 2027) if
    it is complete in time; otherwise the author chooses the venue then (TMLR takes submissions at any time).

## 5. Time, sharing and GPU-hours (R1-CARD-SHARE, R1-NO-TIMEOUT)

- A job may share a card with another process when its memory fits. Speed is not a result. An attempt lost to the
  card or the host is an infrastructure failure and is repeated; the author accepts that risk.
- No wall-clock limit decides a check or an outcome. The run budget of a proposal (T1: 3 × the slowest census record;
  T0: 600 s) stays part of the task, and it decides only on an attempt that had its card to itself.
- GPU-hour figures are reporting thresholds: expansion G.1b 40; G.5 425; P.4 phase 1 40 (the probe counts); D.3a's
  projection 140. Reaching one is reported to the author at once and does not stop the work unless a defect is found.

## 6. Next actions by owner

- **Compute and Local** follow the live assignments for the D.3b production note, runner and terminal audit. Keep the offline gate release and the D.3b launch on their separately signed paths.
- **Coordinator** publishes reviewed units and authorised notes after their checks, updates the live queue and
  routes any decision that changes the experimental design or launch scope.
- **Writer and design** keep the outcome readings and evidence in sync. Use the [claim-to-table sheet](../docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
  to place the actual effects and intervals in the manuscript when released. Writer edits the standalone LaTeX
  checkout. The coordinator records the reviewed manuscript commit at `papers/manuscript` in this repository.

## 7. Author decisions

Use the [live decision list](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/AUTHOR.md) for
open design choices, phase-specific signatures and test releases.
