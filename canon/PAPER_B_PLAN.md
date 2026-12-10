# Paper B (route R1): the plan as it stands

**Evidence as of 10 December 2026.** D.3a and D.3b have released their paired campaign results. A3 and
the full A5 family are frozen. The offline gate and formal C1 results are pending. See §4 for
the current work order. [PLAN §10](../docs/r1/PLAN.md#10-open-decisions) and the published launch notes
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
Its fresh audits cover 144 terminal-versus-start and 452 retained-edge comparisons from Sweep 1.
For example, on digits with append-only memory, the median recorded-minus-fresh increment
was +0.001253 in raw validation units across 108 post-first keeps from 18 roots. Show the node/memory denominator and the
variation across cells. This is a descriptive remeasurement of selected trajectories. Discarded
edits were outside its retained-edge audit. Cite the published aggregate with its Paper C provenance;
keep B's C1 estimates, gate and D.3 contrasts on their own declared populations.

### When one-step decisions suffice

Use two panels from Paper C's [finite verification experiment](../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
in the main text immediately after B's fixed-price theorem. In the NF/NI control the policies agreed on
every action on all 32 paired seeds at both prices. This checks the implementation against the theorem.
The second panel illustrates
its **boundary**: with three run credits, identical actions, and a one-run signal of accuracy 3/4,
the one-step reference earns 3/8. The planner earns 9/16 when the signal arrives before the next
decision and 3/8 when it arrives after the final choice. The payoffs are exact for this constructed
world. Attribute the experiment once to Paper C; the full timing, price and signal-quality sweep
and the real-task test of longer-horizon policies belong there.

Review the five planned offline checks in the manuscript appendix. Prioritize whether past executed
results improve out-of-sample prediction given the same proposal history, and whether comparison
residuals are correlated within incumbent spells. Use released logs and existing approved data access.
Report the coverage and uncertainty of each completed diagnostic and identify checks still pending.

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
| Arms | A0 default; A1 index policy; A2 A1 + rule layer; A3 tabular forecaster; A4 LLM self-assessment; A5 fine-tuned small LM; A6 after the gate only | R1-C3 (ladder), R1-ARMS-DECISIONS |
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

| Track | Released evidence at 10 December | Next scientific readout |
|---|---|---|
| T0 labels and forecasting | Both sweeps audited; train/dev counts are 593/276 (Sweep 1) and 850/422 (Sweep 2). The December development comparisons are in §1. | Report prediction and priced decision utility with their own denominators. |
| T1 labels | The [train/dev release](../docs/r1/reports/t1_traindev_neg_inf_20261206/REPORT.md) contains 703 rows (487 train, 216 dev) under the signed negative-infinity rule. | Evaluation release follows its own authorization. |
| Arms and offline gate | A3 and the A5 family are frozen. The preregistered gate remains unread. | Review the A4 amendment and authorization. Resolve the supplementary freeze or record the signed omission path, then complete the release checks and read the gate once. |
| C1 control errors | Both T0 sweeps are audited. Formal C1 rates are pending. | Review and bind the C1 analysis with the existing pre-release procedure. Run its label-free chain check before test release and calculate the rates after the authorized release. |
| D.3a rule campaigns | Seven arms × 126 matched instances = 882 campaigns. A2 − A0 was −0.040 σ_node [−0.183, +0.103]; A2 − A0R was −0.033 [−0.167, +0.101] (unadjusted 95% intervals). Holm rejected none of eight contrasts. | Report the estimates and their uncertainty. This comparison did not establish equivalence. Carry the [coverage limits](../docs/r1/reports/D3A_MECHANISM_COVERAGE_20261201.md) with the mechanism counts. |
| D.3b learned arms | Final results released for 252 campaigns. A5 − A2 was +0.231 σ_node [0.028, 0.433] (unadjusted 95% t interval, Holm-adjusted p = 0.129). None of the five declared contrasts passed Holm correction. | Put the four arm rows, five paired contrasts and declared reading in the manuscript. |
| Manuscript | The reviewed main draft includes D.3a and the development forecast table. | Add D.3b and the two E-SYN panels now. Fill C1 and the offline gate after their respective releases. Keep proof checks under R1-PROOF-POLICY. |

Sources: [D.3a analysis record](../docs/r1/reports/d3a_analysis_20261201/RECORD.md),
[D.3b released table](https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md),
[10 December Writer checkpoint](https://github.com/dowlingwong/Agent_paper_B/blob/75075a0e/reports/20261210-writer-round-d3b-published.md).

## 4. Order of steps (R1-STEP-ORDER)

No calendar date decides anything. A step starts when the steps it depends on are complete and reviewed; no step is
cut, shortened or reordered to meet a date.

**Current priority, 10 December.** Start A4/gate and C1 in parallel with the manuscript update.
Prepare HPO-REF as the first new Paper B experiment and advance D.3c through its authorized
engineering smoke. Paper C can prepare the Q2 design in parallel. Consider new Paper C collection
once both Paper B evidence tracks have recorded concrete progress, under a separately reviewed and
authorized stage. The [runbook work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#2-work-order-and-ownership)
specifies owners and handoffs. HPO-REF and D.3c retain their optional status for submission.

The original dependency sequence follows. See §3 for completion status.

**To the gate**

1. Complete and seal expansion G.1b. A node with determinism PASS joins G.5 through an addendum under S9.
2. Review the sd-matched G.5 assembly and finish the note checks. Publish the signed authorization and collect the labels.
3. Complete the Ada P.4 probe, sign the phase-1 note and run training. Prepare the probe in parallel with G.5.
4. After labels complete for the T1 set, publish the train/dev release. Apply the reviewed target consumers to
   SFT, training and fitting as appropriate.
5. Freeze the trained and calibrated arms after the reviewed preregistration amendment. Read the gate once (B.7).

**To the closed loop** (beside 1 to 5)

6. Merge the reviewed screening fix, repeat the smoke, obtain the launch signature and run the screening measurement.
7. Complete the reviewed G2 constants and verify-seed check, then use the frozen D.3 declaration (rev 7 for the released D.3a analysis).
8. Finish the runner and audit. Check an ETP L40S or TOpAS A100 through HTCondor in parallel with implementation,
   then run the per-arm smoke on a matched GPU layout.
9. Launch D.3a under its authorization and D.3b under its authorization after arms freeze, whatever the gate verdict.
   D.3c may enter after G.5 and arms freeze under its own approved design and authorization.

**To the paper**
10. Test release rows and the post-freeze reads; the manuscript with the numbers. The submission version is complete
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

- **Local** advances A4 and the C1 analysis and release checks. **Compute** prepares the HPO-REF
  launcher and D.3c engineering smoke, then operates authorized runs as their prerequisites are met.
- **Coordinator** publishes reviewed units and authorised notes after their checks, updates the live queue and
  routes any decision that changes the experimental design or launch scope.
- **Writer and design** add D.3b and E-SYN from the released evidence and bring LADDER into the main
  results table as a simple same-proposer reference. Use the [claim-to-table sheet](../docs/r1/proposals/PAPER_B_CLAIM_TABLE_SHEET_20261126.md)
  to place the declared effects and intervals in the manuscript. Writer edits the standalone LaTeX
  checkout. The coordinator records the reviewed manuscript commit at `papers/manuscript` in this repository.

## 7. Author decisions

Use the [live decision list](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/AUTHOR.md) for
open design choices, phase-specific signatures and test releases.
