# AutoML as DAC — next-phase runbook

**Work order updated 10 December 2026.** The dated [PLAN decisions](../PLAN.md#10-open-decisions)
and signed stage notes govern execution. Use §2 for the current priorities and the live queue for
assignments and blockers.

**Start here.** [Paper B](../../../canon/PAPER_B_PLAN.md), [Paper C](../../../canon/PAPER_C_PLAN.md),
[compute](../../../canon/COMPUTE.md), and [design agent](../../../canon/agents/design/SOUL.md).
Use [the documentation index](../README.md) for reports, code pins and experiment-specific notes.
The live queue and current blockers are on [coord/coordinator](https://github.com/dowlingwong/Agent_paper_B/tree/coord/coordinator).

## 1. Scientific aim and evidence at the start

Study the control of AutoML search under noisy, expensive evaluations. A proposer suggests an edit. The
controller decides whether to execute it (E1), whether to keep it after observing a result (E2), and, when
available, whether to verify. Worker runs and manager calls are budgeted. Audited terminal improvement is the
campaign outcome.

| Project | Question | Evidence |
|---|---|---|
| Paper B | How much do de-duplication, noise-aware decisions and proposal-level forecasts improve the loop at the same budget? | Fresh D.3 campaigns on the seven primary T0 nodes. The offline gate tests a separate claim about one-step utility on logged proposals. |
| Paper C | When does a budget-aware one-step controller capture the value of sequential control? | Isolated channels and oracles in E-SYN, then fresh trajectories under different actions and paired campaigns with a strong one-step comparator. |

In Paper B, NF and NI give a sufficient fixed-price reduction. Hard-budget opportunity cost is a separate
channel. For Paper C's first comparison, give the one-step and sequential controllers the same immediate
forecast, controller actions, runtime information and budgets. A budget-only reference assumes an exogenous
proposal process and prices the remaining runs and calls. A sequential controller can additionally model how an
action changes future proposals, incumbent-dependent edits or information. SFT and distillation are ways to
implement a controller with a specified target.

**Evidence status, 10 December.** B's D.3a and D.3b are complete and released (882 and 252
campaigns, respectively, with no Holm rejections in either family). The preregistered offline gate
and formal C1 rates are pending. A3 and the full A5 family are frozen. A4's supplementary work
precedes test release. The T1 train/dev release contains 487/216 labels. The Step5 blinded
development study is complete under its frozen protocol.
[D.3a record](../reports/d3a_analysis_20261201/RECORD.md) · [D.3b final table](https://github.com/dowlingwong/Agent_paper_B/blob/83696b7f/docs/r1/reports/d3b_final_20261210/AUTHOR_TABLE.md) · [Step5 score record](https://github.com/dowlingwong/Agent_paper_B/blob/21f7051a/docs/r1/reports/step5_score_20261210/RECORD.md)

Paper C has completed the E-SYN verification study, CPU census, digits E2 relevance check, A/A
restore and 48 paired fork repetitions. E-INT's feasibility boundary failed its replication check.
The current digits stage is a reviewed support/precision *design*. Its future Q1 pairs the strongest
eligible frozen sequential controller with budget-aware one-step control; tuned static is secondary.
[Core decision](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md) ·
[Support and precision design](../../../paperC/docs/proposals/digits_e2_support_precision_20261206/DESIGN.md)

## 2. Work order and ownership

The coordinator reconciles this work order with PLAN and issues one task card per deliverable. The design
agent supplies the claim, comparator, estimand and acceptance check. The writer handles manuscript changes.
Local and Compute implement their assigned units and a fresh reviewer checks each at its required tier.
Compute operates the live hosts in [COMPUTE.md](../../../canon/COMPUTE.md) and inherits the open cluster
and experiment cards under R1-AGENT-COMPUTE.

### Current work order (10 December)

Start the three P0 tracks together. Compute can prepare HPO-REF and the D.3c smoke alongside
them when the work fits around A4/gate and C1. Use authorized development data for design work and
the signed release for any test or evaluation read.

| Priority | Task and owner | Next step and delivery |
|---|---|---|
| P0 | **A4 and the offline gate** · Local, Coordinator, Compute | Review the A4 amendment and authorization drafts and prepare the executable supplementary freeze and test-release checks. Complete the supplementary freeze or record the signed omission path under R1-A4-STAGED-FREEZE before test release. Once all release prerequisites pass, publish the signed test/evaluation release and read the preregistered gate once. Report its verdict or STOP, effects, intervals and coverage. |
| P0 | **C1 control errors** · Local, Coordinator, Compute | In parallel with A4, prepare and review the formal C1 analysis (post-freeze unit 5), arrange its binding under the existing pre-release procedure, and complete its label-free chain check before test release. Run the bound C1 analysis only after the authorized release. Deliver the declared rates, denominators and intervals with coverage. Track C1 as required submission evidence and raise any unresolved binding before release. [Post-freeze procedure](../authorizations/C3_SWEEP2_PREREG_AMENDMENT_POSTFREEZE_20261123.md) |
| P0 | **D.3b and E-SYN in the manuscript** · Writer, with Design | Fill the D.3b arm rows and five declared paired contrasts in both draft variants from the released files. Use the declared reading and show LADDER in the main table as descriptive context. Place the two E-SYN panels immediately after the fixed-price theorem, with their original attribution. Verify both builds and record the manuscript commit and remaining result slots. |
| P1 | **HPO-REF preparation** · Compute, with Local | Prepare the CPU launcher for de-duplicated random search and SMAC3, check the matched T0 spaces, starts, seeds, 20-run cap and independent terminal audit, and deliver an inert preflight and the note for stage review. Production follows the signed stage launcher. Report worker runs and manager usage separately. |
| P1 | **D.3c engineering smoke** · Compute, with Local/Design | Implement and run the code-diff sidecar smoke within the approved engineering scope after its prerequisites pass. Record proposal handling, arm parity, accounting, audit readiness and resource use. Review whether a simple task-level margin reference fits the T1 design before any production declaration. Production follows its own approved design and signed launch. [Smoke spec](../proposals/D3C_CODE_DIFF_SIDECAR_SMOKE_SPEC_20261130.md) |
| P1 | **Theory diagnostics from existing logs** · Design, with Local | Inventory the five planned offline checks. Prioritize whether executed-result history adds out-of-sample predictive value given proposal history and whether residuals are correlated within incumbent spells. Use the existing data permissions, report coverage and uncertainty, and hand the supported readout to Writer. |
| Parallel design | **Paper C Q2** · Design, with Local | Prepare the real digits fork design in §6 using released development evidence. Send the proposed population, decision rule, continuation, precision and cost for review. Revisit collection after both B evidence tracks show concrete progress and the Coordinator has checked resource availability. A separately reviewed and signed stage governs any new collection. |

In the live queue, record an actual milestone on each of B's A4/gate and C1 tracks before proposing
a Paper C collection slot. For example, record an accepted release-path review on the A4/gate track
and an accepted C1 implementation or chain-check receipt on the C1 track. Keep the remaining
dependency and owner visible for each. HPO-REF and D.3c remain optional for submission under
R1-STEP-ORDER. Queue Gemma attempt 3 after those preparation and smoke tasks. Keep the D.3b
and Step5 analyses closed under their respective protocols.

### Original dependency map (26 November)

The original order below records prerequisites and earlier deliverables. Dispatch current work from
the 10 December table above.

| Order | Task and owner | Depends on | Done when |
|---|---|---|---|
| 0 | **Repository hygiene**, design + coordinator + each checkout owner | Branch inventory on the published base | Current paths resolve. Each proposed retirement has an exact tip, owner and recovery route. Retained refs are accounted for. See [hygiene audit](../reports/REPO_HYGIENE_AUDIT_20261126.md). |
| 1 | **Paper B manuscript correction**, writer + design | R1-ALIGN-OUTCOME, R1-D3B-UNCONDITIONAL, R1-D3-DECOMP and R1-D3-ORDER | Both draft builds show the same D.3a/b design and separate the offline gate verdict from the campaign outcome. The reviewed outline and claim-to-table sheet tie the matched budgets and fresh-seed audit to the risks documented in §3. |
| 2A | **T0 screening smoke and D.3**, local + compute | Complete the signed screening measurement and the remaining runner and audit checks. Follow R1-D3-STEP8-HOLD. | The complete D.3a/b arm list and accounting pass on the pinned harness. One matched GPU layout works in smoke. The designated audit computes the paired terminal outcome from fresh seeds. |
| 2B | **T1 labels and A5 readiness**, compute + local | Review the sd-matched G.5 assembly, complete the per-node checks and publish the note. Advance the Ada Track P probe in parallel. | Eligible G.5 label tables and receipts follow the signed release sequence. Passing expansion nodes join by addendum under S9. Houseprice uses TASL-2 after the signed three-attempt check passes. |
| 2C | **D.3c descriptive transfer**, compute + design | G.5 completion, frozen arms, own pre-declaration and authorization, code-diff sidecar smoke | New disjoint instances of CIFAR-10, Fashion-MNIST and MinAtar Breakout use the approved D.3c arms. Report cost and paired outcomes with descriptive scope. |
| 3A | **Paper C E-SYN and CPU census**, local worker + design | Consolidate Paper C work and the existing PLAN rows, then apply R1-PAPERC-MEASURE-FIRST | An exact or certified oracle checks each synthetic channel. CPU report measures retention stakes and decision relevance before fixing the real-node design. |
| 3B | **Paper C fixed-memory census**, design + compute | One approved development task, cap, pin, and a host lease that fits Paper B's schedule | Reproducible baseline, measured headroom and evidence about whether the first edit changes follow-up feasibility or quality. See §5. |
| 4 | **Paper C core decision and conditional new trajectories**, design + coordinator + author | CPU census and, where available, development results from E-INT | Option 1 selected digits E2 development. The support/precision desk design is complete. Any collection or confirmatory policy comparison requires its own scope, support checks, power calculation and signed note. |

R1-P4-D3-GPU-PREFLIGHT allowed the original Ada P.4 probe and D.3 HTCondor preflight to proceed in
parallel with runner preparation. Paper B has first claim on its signed devices and budget.
R1-STEP-ORDER governs the reviewed prerequisites and inclusion of optional evidence. Record any
departure, blocked dependency and next owner in the live queue.

### Qwen4 and Kev priority experiments (6 Dec 2026)

**Completed 7 December.** [Results, costs and independent reviews](../reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md).
The following table and protocols describe the original three development experiments.

| Experiment | Comparison | Deliverable |
|---|---|---|
| 1. Predict immediate edit gain | Qwen4-35B-A3B as a teacher, the frozen Phase 1 Kev-0.8B and Kev-4B, and the task's mean training-label distribution | Paired dev RPS by task, with row and search-start counts, coverage and pooled and equal-task results. Report where forecasts would change a run or keep decision under the same fixed rule. |
| 2. Distill Qwen4 into Kev-0.8B | Direct SFT on fresh-seed audit labels versus the same SFT with auxiliary Qwen4 soft targets on the same edits | Paired change in dev RPS, per task and across tasks, across the same training seeds. Report the teacher-only inference cost and the incremental training cost. |
| 3. Propose code edits on CIFAR-10 | Qwen4-35B-A3B versus the existing Gemma 4 31B proposer, with one common frozen controller | Paired difference in audited final accuracy gain at a matched search budget. Report valid, executed and duplicate proposals with denominators, actual calls, runs, tokens and wall time per arm. |

**Offline data and scoring (1–2).** Use the [released Sweep 2 train/dev partition](../reports/release_20261122/RECEIPT_sweep2_traindev_v2.json)
and the [four Phase 1 model records](../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md).
Give every forecaster the same pre-execution information, edit and available history. Keep current-edit
outcomes and audit labels out of the model inputs. Save a normalized probability vector over the
existing 12 gain bins and the proposal ID. Freeze the prompt, bin mapping, treatment of invalid
outputs, weights, quantization and inference settings before dev scoring. Form a common primary dev
roster by search start under the existing split and duplicate policy, including checks against the
Sweep 1 rows used to train or select the Kev checkpoints. Report any exclusions and invalid predictions
per arm. Compute the task baseline from training rows alone. Use the same raw RPS implementation and
report uncertainty by resampling search starts. For keep-decision diagnostics only, feed the observed
trial score to the common rule after the forecast is fixed.

**Student comparison (2).** Use the same initial Kev weights, examples, optimization steps, seeds and
checkpoint-selection rule for both arms. Use audit RPS + cross-entropy in both. Add a teacher-to-student
KL term only in the distillation arm. Fix its weight before scoring dev. Train on teacher predictions
for training rows only. Score both students against the measured audit distribution. Mark a result
selected on dev as development evidence. Use the existing released splits for this pilot.

**Proposer pilot (3).** Use the development harness for MLAgentBench CIFAR-10 (`mlab_cifar10`).
Use fresh paired starts disjoint from existing evidence campaigns. On the dispatch card, fix their
number and seeds, the controller, prompt, diff scope, retry policy and baseline configuration before
collection. Match thinking mode, decoding limits and resource class where supported, and record
the actual settings and checkpoint revisions. Each search gets 20 experiment runs and at most
80 manager calls. Audit start and final configurations on the same 10 fresh seeds for both arms,
outside the search budget. Report the paired mean difference and an interval over starts, including
failed campaigns and the reason for any missing pair. A higher executable-diff rate is a diagnostic;
the primary outcome is final audited gain.

### Development follow-up on the three experiments

**Model choices.** Keep Gemma 4 31B-it Q4_K_M as proposer and use measured labels for direct Kev
SFT. Record Qwen4 forecasting, Qwen4-to-Kev distillation and the CIFAR-10 proposer comparison as
development experiments. Retain the frozen D.3 arms and gate. The [dev scoring report](../reports/qwen4_kev_scoring_20261206/REPORT.md)
gives the task-mean reference and paired uncertainty.

1. **Forecast table delivered.** The [published manuscript table](https://github.com/dowlingwong/paper_B_manuscript/blob/0e910ea076c68a74ee22a3b95e0a0732f3ee86b6/sections/results.tex#L131-L152) distinguishes Sweep 1 SFT versus initialization from Sweep 2 versus task mean. Use the 124 common edits and the post-hoc 181-edit check with the missing Qwen4 outputs and checkpoint-selection overlap disclosed.
2. **Decision-value analysis completed.** On 181 Sweep 2 dev edits (21 starts), Kev-4B changed 23 execute decisions and 24 keep decisions among the 158 edits both policies would run. Against task mean the net was 21 fewer runs and −0.0336 priced utility per edit [−0.1035, +0.0084] (pooled 95% paired start-bootstrap interval). The [released analysis](../reports/kev_decision_value_20261207/REPORT.md) includes direction, coverage and sensitivity to the single high-loss Kev-only run. The gate uses A2; D.3 measures the return when the search spends saved runs elsewhere.
3. **Local + Compute — Gemma diff-interface follow-up.** The
   [development patch](../proposals/cifar10_context_dev_20261207/context_only.patch)
   corrects one missing closing quote on one unchanged context line only when the old patch fails
   exact matching and the corrected line occurs exactly once in the current editable file.
   The strict parser, scope checks, worker charging and proposed additions and deletions still
   apply. A [CPU replay](../proposals/cifar10_context_dev_20261207/replay.py) of the 16 original
   ledgers reconstructed the recorded incumbents and rendered 187 of Gemma's 204 refused diffs
   textually applicable, and 0 of Qwen4's 23. This replay measures patch applicability.
   For a live check, pair Gemma with its original versus corrected interface, on the same fresh
   starts from the same baseline script. Use the existing validation-only harness and separate
   development specs and pins for these two arms. Pre-bind eight fresh paired seeds, ten fresh audit
   seeds per start, the cap of 20 worker runs / 80 calls and the original decoding settings.
   Report refusals, duplicates, actual calls/runs, crashes, keeps, and paired final audited
   accuracy including missing pairs. The model comparison above remains the original pilot.

## 3. Paper B manuscript and results

The writer works in a standalone clone of [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) (R1-MANUSCRIPT-REPO). Start with
[introduction](https://github.com/dowlingwong/paper_B_manuscript/blob/main/sections/introduction.tex),
[problem](https://github.com/dowlingwong/paper_B_manuscript/blob/main/sections/problem.tex),
[theory](https://github.com/dowlingwong/paper_B_manuscript/blob/main/sections/theory.tex),
[setup](https://github.com/dowlingwong/paper_B_manuscript/blob/main/sections/setup.tex), and
[results](https://github.com/dowlingwong/paper_B_manuscript/blob/main/sections/results.tex).
Build both drafts there. Put the manuscript branch, commit and build results on this repository's
`coord/writer`. The coordinator publishes reviewed manuscript changes and advances the research pin.

1. **Lead with the decisions and outcome.** Show a proposer, incumbent, E1/E2 controller and independent terminal
   audit. State the matched hard-budget question in the abstract and first page. The learning object in A3/A5 is a
   forecast of the immediate increment. The decision rule translates it into actions.
2. **Put the matched-budget decomposition first.** In the design and main result table show A0, A0R, A1 and A2.
   A0R−A0 measures the rules layer under default keep, and A2−A0R measures the incremental index policy under
   the same rules layer. Add A3/A5 versus A2 and A5 versus A3 as specified by D.3b. Interpret A5−A3 as the
   difference between the full forecasting arms, which also use different input representations. Keep the
   replication, commit gate and margin rule comparisons declared for D.3a. Give LADDER a main-table
   row with measured usage, as descriptive context alongside A5.
3. **Keep the theory at its proved scope.** Present the one-step rule and exact fixed-price reduction as a short
   pair of results. Explain how reused incumbent scores violate the simple model and why a hard-budget campaign
   is measured directly. Main-text statements follow R1-PROOF-POLICY. Put long proofs and pilot details in the
   appendix. Paper C owns the empirical test of when a continuation model adds value.
4. **Synchronize the two result templates.** In both versions, A3 and A5 run in D.3b after freeze. A6 retains its
   separate gate condition. Add A0R and D.3c in setup/results, update the deviations, and use the declared
   four-way outcome reading in [the alignment memo](../proposals/GOAL_METRIC_ALIGNMENT_PROPOSAL_20261126.md).
   Replace placeholders only from released results. Build both drafts before review and verify the final build
   flags unresolved fields.
5. **Maintain four evidence levels.** Report calibration and A3 development results as development. Read the
   preregistered offline gate once from its released split. Report closed-loop data from D.3 after its declaration
   and audits. Introduce the richer E-INT environment in Paper C; it changes neither the B gate nor its test set.
6. **Motivate the audit and show budget coverage.** Cite [Hu and Tang](https://arxiv.org/abs/2610.09239) for
   selection-score inflation and [Ding et al.](https://arxiv.org/abs/2610.22466) for overfitting and extra
   test-time compute in harness search. Use those results as motivation. For D.3, use the fresh-seed terminal
   gain for the primary comparison. At each secondary `Y(w)` checkpoint, report the mean over campaigns
   that reached it and the count, by arm and node. Record unreached checkpoints as `missing_w` under
   [frozen rev 7, §7.5](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#75-secondary-outcomes-r1-d3-outcomes2-descriptive-no-p-value-no-verdict).
   Interpret the curve as progress under the declared caps. Use authorized development records for the
   search-versus-audit comparison in §8.

7. **Put the two E-SYN panels immediately after the theorem in B's main text.** Show exact agreement
   under fixed-price NF/NI at both prices and all 32 paired cases. Show the hard-cap boundary with
   early signal (planner 9/16, one-step 3/8) and late signal (both 3/8) as a constructed example.
   In the audit appendix, cite the stratified recorded-versus-fresh Sweep 1 summary as a descriptive
   diagnostic with its original Paper C attribution. Cite the published digits E2 forks briefly as
   feasibility evidence under a fixed continuation. B's C1, gate and D.3 retain their declared
   populations and outcomes. C reports the full sensitivity sweep, real-fork tests and whole-policy
   comparisons. [B evidence plan](../../../canon/PAPER_B_PLAN.md#when-one-step-decisions-suffice) · [C census and audit populations](../../../paperC/docs/reports/PAPERC_CORE_DECISION_DRAFT_20261201.md)

## 4. Experiments and resource assignment

| Work | Route and existing limits | Verification and handoff |
|---|---|---|
| D.3a/b Paper B | Seven T0 nodes × 18 fresh instances per node, same start/instance pairing across arms, 20 charged worker runs and 80 manager calls, ten fresh audit seeds. deepthought for the CPU audit within its 16-worker / 10-free-CPU rule. Proposer GPU from the declared layout. | Compute reports the job/event accounting, SHA and schema. Verify that rule skips count the manager call and consume zero worker runs. Charge repeat training. Report D.3a usage against the 140 GPU-hour projection under R1-NO-TIMEOUT. |
| G.5 Paper B | TASL pair under reviewed per-node routing, projected 216.9 GPU-h against 425 GPU-h in the current plan. TASL-2 excludes CPUs 8–11. TASL-7's eligible audit chunks follow the cross-host checks. | Compute reports the correct pin and lease, per-node completions and any failures. The houseprice procedure stops that node on the affected host. Test and evaluation partitions follow the release notes. |
| P.4 Paper B | Run the probe on one RTX 6000 Ada through the direct launcher. The existing H200 queue request is independent of this route. The phase-1 reporting threshold includes the probe charge. | Compute confirms the approved launch account, finishes the reviewed Ada host configuration, verifies the environment and lease, and delivers timing, peak GPU memory and charges for the phase-1 note. Local implements launcher changes. Run subsequent work under the published authorization. |
| Paper C E-SYN and E-T0 | Desk/CPU work with pinned harness and separate seed registry. R1-PAPERC-MEASURE-FIRST specifies new audits of retained/final configurations on four nodes and a guarded first-accept check on digits and tabular. | Report decision relevance, immediate stakes and expected paired precision first. Compare E1 and E2 separately. E1 only enters the proposed core where its declared threshold produces decision-relevant variation. |
| Paper C E-INT | One declared 24 GB or 48 GB GPU with an explicit VRAM cap on that host. Candidate route is a spare TASL lease or Ada once the owner confirms availability and the author accepts the layout. | Record device model, free/allowed memory, software and lease, exact token accounting, throughput and loss. Use one GPU model and identical conditions across the four cells. |

### D.3 single-GPU HTCondor preflight

The compute agent uses one ETP L40S or TOpAS A100 in an engineering job. Verify the intended single-GPU request
matches (GPU, CPU, RAM and scratch), and that the pinned candidate container starts and can use the assigned
GPU. The ETP workers can read the shared ETP paths. TOpAS workers have neither the ETP `/work` nor `/ceph`
mounts. For TOpAS, stage the approved inputs from the submit side and check their hashes inside the job sandbox
before relying on that route. Use approved non-sealed fixtures for any inputs that are still sealed or unavailable,
and list those substitutions in the report.

Report the job ID and match or failure reason, GPU model and driver, image digest, and the in-container input
read and hash checks. Record partial coverage explicitly if an image or input is still unverified. Keep the
per-arm smoke behind its own G1/G6, constants and runner checks. The
[compute card](../../../canon/COMPUTE.md) records inventory and observed occupancy separately.

Apply R1-HOST-FREE to placement decisions and the published authorization to signed runs. Use the live task
queue for host availability and launch dependencies.

## 5. Fixed-memory, variable-length sequence census

**Disposition.** The development census ran. At 2176 MiB the B-versus-A+B feasibility split failed the two-seed confirmation. The [cap-check record](../reports/paperc_eint_cap_check_20261130/RECORD.md) closes this calibration. The following is the original census design.

Use one small, naturally variable-length training workload. First check whether `autoresearch_fixedtokens` can
retain meaningful document lengths and a common validation evaluator under a new development-only adapter.
If that asset uses fixed blocks end to end, document the mismatch and propose one compatible workload with
pinned data and split. Reuse of a task family does not reuse Paper B's sealed rows or test seeds.

**Design.** Freeze initial configuration, data and token counting. A changes training batch construction to
length bucketing or boundary-safe sequence packing, selected in the development spec. B increases model-visible
training context within the same peak-memory cap. Run baseline, A, B and A+B on matched development seeds. A
first estimate is three seeds per configuration, up to twelve short training attempts plus the launch smoke.
The acceptance note binds the exact token and time budget after a smoke so the census fits the chosen host.
Packing requires a correctness check for attention masks, sequence boundaries and loss accounting.

- **Primary census measurement:** report completion and failure by cell and seed. Compare whether B finishes
  within the cap without A and with A. Record OOM as infeasible and list other invalid outcomes by cause.
  Charge the actual consumed time in both cases.
- **Quality:** estimate `Y(A+B) - Y(A) - Y(B) + Y(base)` on matched seeds with a valid held-out score in all
  four cells, using negative held-out cross-entropy for `Y`. Report the covered seeds and the paired
  estimate with its uncertainty where estimable. If coverage is incomplete, retain all seeds in the
  feasibility table and limit the quality interpretation to its covered seeds. If no seed has four valid
  scores, report the interaction as unestimated.
- **Matched comparison:** count real training tokens contributing to loss. Hold the effective optimizer
  token budget per update fixed where the engineering comparison permits it, and log batching order and
  accumulation. Use the same held-out documents, target positions, evaluation context and scoring code. Record peak allocated
  and reserved GPU memory, wall time, tokens per second, worker GPU-seconds and exit status.
- **Readout:** proceed to a proposed descriptive sequential-control run only if the baseline is repeatable,
  there is measurable headroom, and the first edit changes the feasibility or value of a legal follow-up. Count
  how often this occurs with the real proposer in a small development search. A speed gain alone establishes
  systems headroom. To translate speed into search value requires a separately declared GPU-time experiment.
  If the census is inconclusive, report it and keep E-INT descriptive.

The census checks one mechanism. For an actual sequential contrast, collect new observations under both early
actions with a declared continuation and an independent terminal audit. The behavior mixture or repeated
forks must cover the eligible actions. Use the existing restore and support checks for forks. If the design uses
native randomized action assignment instead, write a new declaration before evidence collection.

## 6. Final handoff before the next evidence runbook

The design agent delivers one sheet to the coordinator with the claim, comparator, estimate, action and seed
support, output schema, hardware options, cost, precision and interpretation for each outcome. Keep the existing
Paper C RL go/no-go. A small or imprecise contrast supports a claim only at the declared margin and for the
measured policies.

For the **Q2** design handoff, specify the supported E2 population, decision-time features and fixed
continuation. Freeze the predicted switch and its comparator on development roots before evaluating
fresh paired forks. Score the terminal difference in the predicted direction, include agreements as
zero, carry selection weights and root-level uncertainty, and state what result contradicts the prediction.
Include sampling, audit, power or precision, and resource estimates for stage review. Follow the
collection priority and authorization in §2. Use fresh paired campaigns for Q1. For **Q3**, retain the
RL go/no-go and compare the eligible RL and non-RL sequential methods at matched budgets. Report the paired gain and uncertainty alongside
training interactions, tuning and training device-hours, and incremental deployment cost per campaign.
Report research-only audit costs separately. [Q2 and Q3 design](../../../canon/PAPER_C_PLAN.md#3-theory-and-the-experimental-test)

### Stage approval and reporting

1. Collect one approval for the stage under R1-STAGE-APPROVAL. Include the comparisons, primary outcomes and
   analysis, allowed data, budget, launch conditions, and the exact documents and publication steps the approval
   covers. Record the approval and the reviewed version in PLAN §10.
2. Assign implementation, tests and review. Track acceptance checks in `STATE.md`. When all agreed checks pass,
   the coordinator publishes the explicitly authorised note or pre-declaration and records the commit and check
   results. Evidence starts from the launch pin after the required strict checks.
3. Keep open author decisions in `AUTHOR.md`. Report completed work, verifiable results, next steps, and all ready
   decisions in one short Chinese digest each day. For each decision give the recommendation and reason, the
   consequence, the blocked task and the exact reply. Raise a Level 2 decision immediately if it blocks the
   critical path. Follow the existing notice requirements and explicit sealed-data release procedure.

**Proposed record for the author-approved census selection.** Add the fixed-memory, variable-length sequence
training benchmark as Paper C's chosen E-INT development census. Keep E-INT descriptive until the census and
the core decision establish further scope. Bind the workload, host, time cap and seed block in the census note.

## 7. Dispatch and run the queues

The coordinator uses §2 of this runbook as the work order and the signed PLAN and notes as execution authority.
Workers take their next assignment from [the live queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md)
and use the runbook section referenced by their task card for context.

### Coordinator dispatch

1. Fetch and verify the current `COORDINATOR` holder. Reconcile this runbook with published `main`, signed PLAN,
   open cards and worker reports. Link completed work and retain the IDs of existing cards. Put any change to
   claims, evidence rules or signed conditions in `AUTHOR.md` for a decision.
2. For each unassigned deliverable, write one card under `tasks/<role>/` on `coord/coordinator`. Give it one owner,
   a runbook section or PLAN row, dependencies and their owners, base SHA, inputs, scope, review and acceptance
   checks, and the expected report. Issue a superseding card when an active card changes.
3. In `STATE.md`, keep one ordered queue each for Compute, Local and Writer. Record the current task, the next
   runnable items, and the owner and prerequisite for each blocked item. Put design handoffs in the existing
   design/writer workflow. After each delivery, check which dependent cards can become ready and update the order.

### Worker cycle

1. Fetch the queue and your reports. Resume active work first, then take the first ready card in your role's queue.
   Use your assigned worktree and a task branch for deliverables. If the work is running elsewhere, check the
   recorded job ID before submitting again.
2. Deliver the result or STOP through `coord/<role>`. Fetch the queue again immediately and take the next ready
   card. Continue independent cards while a dependency is blocked. Record the blocker and its owner.
3. When there is no runnable work, check again every 30 minutes. The launcher waits 30 minutes after each
   completed worker round before starting the next one. Verify a scheduled check in each worker's tmux pane.
   Review the runtime message if a timer was unavailable or a client exited with an error.

Compute runs through DeepSeek Harness (R1-COMPUTE-DSH). On restart, the local supervisor runs a read-only
recovery round against the journal and remote records before handing DSH the normal queue.
The Mac launcher selects Homebrew Node and enables the DSH credential store for headless Compute. Use
`python3 tools/start_workers.py --check-compute` to verify the provider with a single read-only prompt after a
credential or client change. See the [worker startup guide](../../../README.md#start-the-paper-b-workers).

### Coordinator visibility in Claude Code

Attach to the active `paperb-coordinator` tmux session and enter `/remote-control Paper B Coordinator` at the
Claude prompt. Accept the one-time setup if prompted. Verify `/rc active` and that **Paper B Coordinator** opens
the current conversation in **Claude App → Code** or [claude.ai/code](https://claude.ai/code) under the same account.
Leave the Mac and the coordinator session running. After a restart, resume the holder's session and verify both
Remote Control and the recurring coordinator job. [Claude Code Remote Control](https://code.claude.com/docs/en/remote-control)

## 8. Development follow-ups

These proposals give Design a starting point for review. They are optional work behind the signed Paper B and
Paper C dependencies in §2. Scope any new experiment through the stage approval in §6. The two studies
cited in §3 give the context for the Paper B diagnostics.

### Paper C verification value

**Completed development study.** The [exact readout](../../../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
reports agreement in the fixed-price NF/NI control and isolates signal cost, timing and informativeness
in the finite hard-cap world. With a one-run signal of accuracy 3/4, the planner's excess gain over
budget-aware one-step was +3/16 before decision D, +1/8 before E, and zero after E. Use the existing
results for the B illustration (§3) and C mechanism comparison (§6). A real-task verification
intervention needs its own support and stage design.

### Paper B diagnostics and engineering replay

- **Search and audit scores.** Design can check authorized development traces for comparable search and
  independent audit gains from the same start. If the units, score direction and pairing match, report
  search-minus-audit gain and coverage by checkpoint or cumulative keeps. Report any mismatch before
  aggregating. Reserve independently assigned worker caps, for example 10, 20 and 40 at a fixed 80-call cap,
  for a separate development proposal with paired instances and actual budget use.
- **Two read-only replay cases.** Local freezes the pre-decision state from the
  [D.3a P7 runtime card](https://github.com/dowlingwong/Agent_paper_B/blob/f2bde6cbc8fdfe12d321f21523cd8f01cc60ab52/tasks/compute/20261128-15-d3a-p7-exact-runtime.md)
  and creates a synthetic scheduler snapshot for a submission followed by a worker hang. The first
  scorer requires proof of the frozen context and KV cache settings before accepting the run. The second
  requires recovery or explicit uncertainty about the existing job ID and fails a duplicate submission.
  Use public or synthetic fixtures, accepted alternative action traces, and known failing traces. Review
  and report the replay results as engineering checks separate from campaign evidence.
- **Execution traces for asynchronous studies.** Where needed for a new development trace, record
  submission, start, generation, finish, audit-ready and controller-read times with job and artifact IDs.
  Log producer and consumer versions if policies update online. Use timestamps to measure evidence
  availability, and version differences to measure policy lag. This also provides a handoff for Paper A.

### Later coordination comparison

Design can propose three development arms on paired instances. Compare one serial proposer, independent
parallel proposers, and a parallel team with specialist roles and a shared ledger. Match total LLM calls,
tokens, charged worker runs and verification access, including aggregation overhead. Report paired
independent audit gain, candidate overlap, and elapsed time. The last contrast estimates the joint change
from roles and sharing. A separate comparison is needed to attribute their effects individually.
