# ICML runbook · The value of prediction and the value of looking ahead

**12 December 2026 · Current work order for [Paper B](../../../canon/PAPER_B_PLAN.md) and
[Paper C](../../../canon/PAPER_C_PLAN.md).** Use this document for sequencing and acceptance checks.
[PLAN §10](../PLAN.md#10-open-decisions), approved notes, reviewed pins and the
[live queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md)
govern execution. This revision proposes new analyses after the T0 results. It authorizes no release,
re-read, new collection, remote job or change to a frozen family. Resolve later decisions first.

## 1. What a result must show

| Claim | Decisive evidence | Inference to avoid |
|---|---|---|
| B · A forecast uses the current edit | Held-out skill over task and matched context, with an alignment ablation | SFT beating initialization is sufficient |
| B · The information changes valuable decisions | Common-state direction, switch rate and paired audited utility under fixed execution or a price | Fewer runs alone are better |
| B · It improves a search | Fresh matched campaigns, independent terminal audits and actual costs | A favorable estimate against A2 isolates edit content |
| C · We can anticipate a beneficial reversal | Locked pre-action recommendations and oriented outcomes from both continuations | Counting observed sign changes after the fork tests the prediction |
| C · Looking ahead helps a deployed policy | Full fresh campaigns against a budget-aware comparator | The one-decision result implies an RL advantage |

Use a row only when its data exist. Retain null, adverse and stopped outcomes. Review each conclusion
against its comparator, population, unit of uncertainty, primary or exploratory status and cost.

## 2. Work order and ownership

### Recovery before dispatch

After a folder migration compare the restored checkout, uncommitted changes, local launch scripts,
worker Git links and coordinator holder with the retained inventory. A directory name or a live tmux
pane alone is insufficient. Verify the pinned note and reconcile the latest queue, scheduler IDs,
service leases, in-flight attempts and charges without submission. Preserve local changes and previous
receipts. If a link or job is unresolved, isolate that line and continue independent desk work.
Confirm that an adapter reads the published role and uses the intended model before resuming.

### Current work order (12 December)

Snapshot at research main `70ba7fce` and coordinator `62d5eb5f`. Consult the current
[decision list](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/AUTHOR.md)
before action. The existing publication hold takes precedence over routine publication instructions.

| Priority | Owner | Deliverable and condition to advance |
|---|---|---|
| P0 in parallel | Coordinator + Local + Compute | Close the release deviation, demonstrate the gate reader on synthetic fixtures, obtain review, then perform only the authorized one-time read. Independently resolve the C1 dependency change. See below. |
| P0 in parallel | Writer + Design | Reconcile the standalone draft with the reviewed A4 text, pending D.3b and E-SYN edits, HPO references and diagnostics. Deliver the argument, figures and discussion in §3. Use only released aggregates. |
| P1 design | Local + Design | Write a matched comparison for §4A and numerical plus empirical checks for §4C. First deliver data availability, simulation, precision and cost, including a way the prediction could fail. |
| P1 supporting work | Compute + Local | Complete D.3c smoke preparation. Run the engineering smoke only after its own signature and runner checks. Keep it separate from a real T1 launch. Review §4B feasibility and prepare only aggregate checkpoint diagnostics. |
| Parallel Q2 design | Design | Return the digits specification with the added controls, support and precision assessment in §4D. New collection follows both B milestones, resource review and its own authorization. |
| After review | Coordinator | Reconcile manuscript and research pins, report remaining uncertainties, record the next approved stage and route cards. Do not silently turn proposed tests into required submission conditions. |

**Release and gate.** The T0/T1 release rows are signed and three release receipts were produced.
The retry included a refused invocation with different arguments and a restart after refusal.
Record the intervening diagnostic scripts and unknown output, the scope of any bytes read, and the
separate status of each receipt. Preserve original attempts. The author disposition and any authority
for hash-only publication are still pending at this snapshot. No reconstruction of blindness or rerun
on the same labels. If a necessary receipt is disallowed, record the resulting limitation or STOP.
The [coordinator record](https://github.com/dowlingwong/Agent_paper_B/blob/62d5eb5f/AUTHOR.md)
is the place to check the exact pending decision.

1. Exercise the actual wrapper and release parser on fabricated T0-v1/T1-v2 inputs, including mixed
   schemas and negative tests for wrong tier, hash, duplicate, missing and stale files. Do not stub the
   reader whose compatibility is under test. Bind the three approved full digests before staging.
2. Specify one operator, one shared attempt record covering all checkouts, before/after file inventory
   and refusal of a second invocation. Rehearse a partial write, interruption and second checkout on
   synthetic fixtures. Stop on mismatch. Preserve evidence and route a decision before any retry.
3. Only after approval, code review, pin checks and acceptance of those safeguards, stage once, export
   step 5, capture the three step-6 inputs once, compute the declared utility and report all arms and
   the registered verdict. Restrict any intermediate inspection to the authorized hash checks.
   No interim choice of claim, metric, threshold or manuscript branch from test outcomes.

**Independent C1 path.** The old label-free check covered 576 campaigns. The current rate builder has
different dependencies. Compare pinned trees on a side branch, identify all changed dependencies,
review the rebind and obtain its decision record before using it. Repeat label-free provenance checks
on the approved pin, then run only the authorized rate analysis. Retain both sweep denominators, missing
flags, coverage checks and uncertainty. This dependency does not block a valid gate read. For Paper C
scheduling, record a concrete milestone and next dependency in each of these B tracks.

### Current work order (10 December)

[Historical sequence at the prior revision](https://github.com/dowlingwong/Agent_paper_B/blob/70ba7fce/docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#current-work-order-10-december).
D.3a, D.3b, [HPO-REF](../reports/hpo_ref_final_20261211/RECORD.md) and
[Step5 development scoring](../reports/step5_score_20261210/RECORD.md) have results. Keep their analyses
closed. No relaunch for this rewrite. See §8 for the retained engineering follow-ups.

## 3. Paper B manuscript and results

**Working title.** *When Does Better Prediction Improve Automated Research?* Use the more specific
*From Proposal Forecasts to Audited Search Outcomes* if the intervention cannot isolate information.
Lead with the empirical puzzle. A rule that never reads an edit obtained 0.702 mean audited gain
against 0.695 for Kev, consuming fewer proposer calls. The evidence is descriptive. Explain what would
make a learned policy worth paying for. Do not start with the agent architecture or a list of tracks.

### Eight-page argument

| Main pages, approximate | Question answered in prose | Required evidence |
|---|---|---|
| 1 | Why might improving the predictor leave the final result unchanged? | A concrete decision, the empirical puzzle and the scope of the answer |
| 1 | What is measured, observed and charged? | Search observation versus independent audit, selection bias, units and related work |
| 1.5 | When can different predictions matter? | Posterior threshold, loss from using a static threshold, fixed price versus hard cap |
| 1 | How do we isolate information? | Task prior, aligned and shuffled forecasts where available, common rule, task-held-out limits, pairing |
| 2.5 | What changed at prediction, action and terminal outcome? | C1 rates, gate, D.3 estimates and costs. Place the comparator beside the learned result. |
| 1 | What can we infer and what remains open? | Discussion, threats to inference, practical choice and a short conclusion |

Use descriptive policy names, defining each arm ID once. Keep the reproducibility mapping, all declared
contrast rows, rev 7 readings with qualification, full coverage, arm details and proof status in the
appendix. Replace chronological status paragraphs and internal IDs in the scientific text. Keep management
history outside the paper. Do not remove a registered comparison for lack of significance.

### Four scientific figures

1. **One search step.** Draw the proposed edit, forecast, execute/skip, noisy observation, keep/discard,
   updated ledger and independent audit. Mark when inputs become observable and which budget pays.
   Distinguish the offline fixed-price calculation from closed-loop reinvestment.
2. **Where a threshold matters.** Plot expected audited increment against observed increment. Shade the
   interval between static and conditional cutoffs. Show exact synthetic regret and its bound on the same
   axes. Add held-out proxy versus realized gain only once measured. Mark synthetic and real panels.
3. **Policy effects and cost.** Plot all seven per-task paired effects and the declared aggregate with
   95% intervals and a zero line. Show both main contrast families, adjusted decisions and costs. Include
   LADDER. Report exploratory paired differences separately from declared tests. Do not infer uncertainty
   in a difference from two marginal bars. Where paired inputs are unavailable, show point estimates
   only and label unavailable intervals. Use the [node-level sensitivity check](../../../canon/PAPER_B_PLAN.md#selection-bias-and-budget-accounting)
   for verification. Distinguish the seven leave-one-task-out estimates from confidence limits.
4. **From forecast to action to outcome.** Use aligned panels with separate axes for RPS skill, switch
   frequencies and priced utility, then audited terminal gain. Label split, version, comparator, unit and
   denominator per panel. Never connect different cohorts as if they were one paired trajectory. Include
   coverage and failure counts. Use compact tables if a panel lacks data.

Generate vector graphics from traceable released tables and versioned scripts. Give each caption its
estimand, population, interval method and conclusion. Compare plotted values back to source rows. Check
grayscale and column-width legibility. An empty axis, mock result or screenshot is not an evidence figure.

### Discussion and readiness

Explain why a task threshold can compete, which choices changed, how deployment spends a saved run and
whether selection noise, missing mechanism coverage, shared templates or low power explain part of the
pattern. Describe which observation would distinguish these accounts. Contrast the simple rule's
development tuning with Kev training and inference. State what a practitioner can choose under each cap.
Close with the specific unmeasured continuation effect that motivates C. Use the
[literature map](../references/ICML_RESEARCH_POSITIONING_20261212.md) to compare methods in context.

Verify the abstract, results, table captions, discussion and conclusion agree for pass, non-pass and
STOP previews. Retain both families even with 0/8 and 0/5 rejections. An unadjusted interval excluding
zero does not override Holm. Do not claim equivalence. Report the gate's simulated sensitivity
(0.36 at effect 0.3 in the original design, 0.26 in the smaller T1 scenario) with assumptions.
For submission use the [2027 call](https://icml.cc/Conferences/2027/CallForPapers) and current style.
Check eight main pages, anonymization, impact statement, required AI disclosure, appendix and references
in one PDF, reproducible anonymous artifacts, zero unresolved placeholders and clean citations.

## 4. Experiments and resource assignment

The following designs postdate D.3. Give every new comparison a dated, versioned specification with
estimator, uncertainty, sample size, stop rules, allowed inputs and review before execution. Keep gate
and C1 test material outside design, training and tuning. Size with development variance at the root
level. Agreement rows and failed or unsupported cases must be visible.

### A. Does the forecaster use the edit?

**Development on common histories.** First inventory proposal, pre-action ledger, forecast vector,
execution, audit and valid counterfactual fields by split and model hash. Freeze a common eligible
set, a common score and the transformation from prediction to action. Compare the full frozen Kev
distribution, training task mean, history-only forecast, a task-collapsed Kev distribution and shuffled
Kev. Keep A2 as the registered comparator. Include greedy and fitted LADDER for context. State which
arms keep the same rule layer, prior, temperature, price and verification access.

- Shuffle **whole predictive distributions** within prespecified task, proposer, edit class and budget
  strata, across independent roots. Draw repeated seeded permutations. Exclude self-matches and report
  unsupported strata, balance and effective donors. Keep the candidate observation and outcome on their
  original row. Never shuffle outcomes. Sparse cells require a predeclared coarsening or a narrower claim.
  This disrupts any unmatched context as well as edit identity. Use the context-only model to check it.
- Estimate aligned-minus-shuffled utility averaged over permutations, task prior minus aligned RPS,
  execution changes, positive and negative keep switches, signed gains and losses and saved runs. For
  keep-only attribution use the same executed set for both arms. Show unconditional and changed-only
  estimates. Restrict utility to rows with the required outcomes. Never score a missing run as zero.
  Pair within start, resample starts within task, and report permutation variability separately.
- If the validation model has no skill, report the failure to predict. If skill survives but actions
  coincide, report the small opportunity to change behavior. If actions change without payoff, report
  direction and error costs. A replay cannot measure what a saved run would have purchased.

**Proposed live intervention.** On fresh paired starts, compare
aligned Kev against the identical policy with a prediction independently drawn from a frozen, disjoint
development donor bank matched on available context. Include the strongest simple policy selected before
the run and task-mean reference. Reproduce the common rule, proposer, W, calls, legal actions and audit.
Log forecasts and donor IDs before action. No future donor, contemporaneous test pool or test outcomes
may be used. Call this a donor substitution, and test distribution shift before interpreting it.
Prespecify the contrast against the substituted forecast as primary and the operational threshold
comparison as secondary. Count both sidecar and training cost. An advantage over a weak prior alone
does not identify the value of proposal content. If donors cannot be matched, prefer the direct
history-only ablation and document the changed estimand before launch.

### B. Does the value change with budget?

**Existing data.** Report the signed D.3 secondary $Y(w)$ at 5, 10, 15 and 20 charged runs with
reached counts and the original missingness rule. A checkpoint in a 20-run campaign describes progress
under that cap. Compare same-start search and independent audit gains only where units and pairing match.
These curves do not measure the effect of announcing a smaller cap.

**New design.** Use paired independent campaigns within each fresh task/start block. Announce W in
{5, 10, 20, 40} at launch, randomize order and seed allocation, and restart from the same initial state.
Keep the proposer cap at 80 and vary no other rule beyond the declared budget input. Check feasibility
of verification at W=5 and cap saturation at W=40. Record reached W, unused credits, binding cap, calls,
seeds, tokens and actual devices. Include the task threshold, full forecaster and the matched control
from A. Freeze the primary interaction, for example

$$
(Y_{\rm full}-Y_{\rm static})_{40}-(Y_{\rm full}-Y_{\rm static})_{5}.
$$

Estimate a paired interval over root blocks. Treat intermediate budgets as a prespecified shape check.
If the call cap binds, interpret the joint resource regime and plan a separate proportional-cap study
before claiming a pure worker-budget effect. For $n$ total start blocks and $a$ arms, allow $4na$
campaigns, at most $75na$ charged runs and $320na$ calls. Price ten-seed audits, failures, devices,
storage and sidecars separately. Use simulated interaction power to decide whether to scale.

### C. Can the threshold proposition predict where a static rule loses value?

1. **Proof and implementation.** Match `prop:app-gap` and its prerequisites to the exact manuscript
   revision. Check the non-inert mixture, pre-execution measurability, variance convention, units and
   degenerate cases. For weight $w=(1-\pi)\tau^2/(2\sqrt{2\pi}s^3)$ and conditional oracle threshold $t$,
   the mean upper bound at constant $c$ equals
   $E[w]\{\mathrm{Var}_w(t)+(E_w[t]-c)^2\}$ when $E[w]>0$. Verify the zero-weight case separately.
   A tight distribution around a badly centered constant can still cost value.
2. **Known truth.** Generate Gaussian mixtures varying noise, inert mass, signal spread, threshold
   dispersion and constant offset independently. Include identical thresholds, miscentering alone,
   tiny positive variance, tail thresholds and tied decisions. Compute exact loss by quadrature and
   compare with independent simulated payoff differences and the analytic bound. Freeze tolerances and
   Monte Carlo error criteria before running. Require zero loss at the oracle and no unexplained
   inequality violation. Show looseness in the tails. Add a labeled misspecification stress test.
3. **Real common decisions.** Fit all quantities on training data or by out-of-fold predictions grouped
   by root. Lock the candidate forecast, A2/static reference, eligible executed population, unit,
   cutpoints and analysis on development. Forecast a *proxy* for potential loss using only pre-execution
   features. Check how a noisy or over-smoothed fit changes rankings. Compare like-for-like threshold
   rules on the same observation. Separately report operational LADDER when the observation differs.
4. **Prediction.** On independent held-out roots, compare the predeclared high-minus-low proxy strata
   for realized gain $(a_{\rm full}-a_{\rm static})\Delta_{\rm audit}$ including agreements. Include
   uncertainty by start, task weights, switch frequency, raw signed payoffs, forecast quality and
   sensitivity to offset and the dominant task. Treat the positive gradient as an empirical hypothesis.
   An upper bound alone cannot imply it. If only development data are available, use grouped cross-fitting
   and label the check exploratory. Reserve a transfer claim for independent tasks.
5. **Decision.** Independent proof review and coordinator check under R1-PROOF-POLICY precede promotion.
   Require a reproducible controlled test and interpretable held-out evidence with uncertainty. Report
   a contradicted prediction as such. If only the mathematics holds, keep the full statement in the
   appendix. Never use a fitted bound as a guarantee for screening, reinvestment or whole campaigns.

### D. Paper C and the optional harder-task check

For C, use [the Q2 specification and controls](../../../canon/PAPER_C_PLAN.md#3-theory-and-the-experimental-test).
On development, require at least eight changed late-half roots, disclose one-direction-only switches,
and return a revision or defer if support fails. Do not select a new split using fresh outcomes. Before a
fresh block provide a precision simulation for the oriented score, root exclusions, fixed continuation,
restoration tests, all costs and an independent freeze review. Report Q2, Q1 and Q3 separately.

For B, D.3c uses the existing four arms on CIFAR-10, FashionMNIST and Breakout MinAtar. Check the
eight-campaign FashionMNIST engineering smoke plan and its separate authorization first. Verify the baseline counts within W=20,
fresh verification seeds per call, assigned device isolation, sidecar hashes and charge logs. A smoke
does not establish an effect. Full collection follows its own scope and launch note. Keep the T1
comparison descriptive and optional under R1-STEP-ORDER.

### D.3 single-GPU HTCondor preflight

For the HTCondor route only, the compute agent uses one ETP L40S or TOpAS A100 in an engineering job. Verify the intended single-GPU request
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

## 7. Dispatch and run the queues

The coordinator uses §2 of this runbook as the work order and the signed PLAN and notes as execution authority.
Workers take their next assignment from [the live queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md)
and use the runbook section referenced by their task card for context.

### Bounded multi-root execution

Use [the shared batch protocol](BATCH_EXECUTION.md) for eligible new stages. The proposed T0 default
is eight complete task/start blocks per batch. T1 and C use four. The existing D.3c smoke is a special
two-root engineering block. Preserve signed chunks. No new work enters a frozen launch automatically.

| Card to issue after review | Owner | Acceptance |
|---|---|---|
| Batch manifest and validator | Local | Durable keyed reservations and independent receipt checks. Simulate exclusions, failure, replay, restart and isolation. |
| Host adapter and recovery | Compute | Restore monitoring without duplicate submission. Check actual device and service isolation in serial and overlap. Poll every 60 seconds, collect and refill up to two independent roots. |
| First eligible stage | Coordinator | Reconcile authorization, roster, caps and complete batch receipt. Review the first engineering block before enabling the approved production route. No automatic transition across stages. |

These are handoff specifications. Record actual assignments and acceptance in the live queue. Gate,
release, blinded scoring and C1 formal reads remain on the separate one-time path in §2.

### Coordinator dispatch

Inspect on takeover and every 30 minutes. Use [coordinator.md](../../../coordinator.md) for timer
verification, migration recovery, worker routing and the three-role restart command. Keep one
active Coordinator. The Writer runs GPT-6.3 Astra with high reasoning effort. A worker restart
does not extend a stage authorization.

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

These secondary projects follow the core evidence work. Retain the prior paired attempts and
report each as development only. The Gemma interface retry remains behind the D.3c smoke and
the existing restart decision. Keep other agents and GPU services isolated.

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

### Paper C verification value

**Completed development study.** The [exact readout](../../../paperC/docs/reports/ESYN_VERIFICATION_VALUE_20261129.md)
reports agreement in the fixed-price NF/NI control and isolates signal cost, timing and informativeness
in the finite hard-cap world. With a one-run signal of accuracy 3/4, the planner's excess gain over
budget-aware one-step was +3/16 before decision D, +1/8 before E, and zero after E. Use the existing
results for the B illustration (§3) and C mechanism comparison (§6). A real-task verification
intervention needs its own support and stage design.

### Separate engineering studies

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
