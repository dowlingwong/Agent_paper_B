# ICML runbook · The value of prediction and the value of looking ahead

**23 Dec 2026 · R1-BC-QUALITY-EXPANSION-DEC23 & R1-BC-QUALITY-X2-X1-DEC23.** Execute the [quality-first expansion (E1–E6, X2, X1)](#quality-first-six-experiment-expansion) within **100 GPU-h / 100 CPU-h for E1–E6** plus **125 GPU-h / 30 CPU-h for X2 and X1** (combined ceiling **225 GPU-h and 130 CPU-h**, ~205.5 GPU-h and ~47.5 CPU-h projected) to close all co-author review gaps on loss severity, PriorBand prior decay, same-backbone edit attribution, prospective neural lookahead (`SGD-DL`), real code-editing tasks (`D.3c-Core`), scarce-versus-abundant run budgets (`§4B-Core`), zero-shot unseen-task & stronger-proposer transfer (**X2**), and full end-to-end `2×2` factorial trajectories (**X1**). Protect `deepthought2` and the `R1-B-4A-REPEAT-1878` single terminal audit first. Right-size `§4F` (`N <= 84` starts, `<= 60 GPU-h` or offline fallback) at the 24 Dec checkpoint so `E3–E5`, `X2` and `X1` take GPU priority.

**22 Dec 2026 · R1-BC-JOINT-DESIGN.** For the [joint candidate](../../../canon/PAPER_BC_PLAN.md), follow the [Prediction × Planning runbook](PAPER_BC_PREDICTION_PLANNING.md). First design a common-root E2 comparison of edit visibility and continuation-aware choice (`E3` below authorizes its execution after Science stage ACCEPT). Review the interaction, practical sufficiency and full-policy evidence separately. Preserve both manuscripts, historical experiment labels and all execution priorities below.

**22 Dec 2026 · R1-D-INFRA-DEC22.** [Paper D engineering](PAPER_D_GRPO.md) has its own queue entries, evidence and costs. Preserve the entire B work order below. D yields to B and cannot spend B/C allocations.

**19 December 2026 · Current work order for [Paper B](../../../canon/PAPER_B_PLAN.md) and
[Paper C](../../../canon/PAPER_C_PLAN.md).** Use this document for sequencing and acceptance checks.
[PLAN §10](../PLAN.md#10-open-decisions), approved notes, reviewed pins and the
[live queue](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/STATE.md)
govern execution. The [parallel order](#parallel-experiments-and-budgets) opens three bounded lines now.
Honor the original §4A limits, existing blinding and all closed reads.

**Operating rule from 16 December.** [R1-BC-THREE-TIERS](../../../canon/SCIENTIFIC_AUTHORITY.md) governs all work below, including open cards. A pause in the published queue or on the Mac blocks dispatch. Check both and the named holder. Design and scientific review are functions of one Science agent. Existing experimental definitions and scoped releases keep their exact bounds.

## 1. What a result must show

### The three research questions

R1-BC-RESEARCH-QUESTIONS fixes the programme below. The numbers here describe the shared
questions. Retain Paper C's existing Q2 → Q1 → Q3 sequence and the signed outcome definitions.

| Research question | Paper and procedure | Evidence to deliver |
|---|---|---|
| 1. When can a long-horizon problem be solved as a contextual bandit? When does trajectory RL help? | C · [Reduction and sufficiency](../../../canon/PAPER_C_PLAN.md#when-one-step-control-suffices), §4E and §6 | State the assumptions. Check exact action gaps, then compare whole policies with a budget-aware one-step reference. Test RL against strong non-RL methods only if Q3 qualifies. |
| 2. Does predictive generalization translate into decision and trajectory generalization in automated research? | B · [L1–L3 and outer selection](#f-generalization-and-outer-model-selection) | For each supported population, show independent RPS, priced utility and terminal gain against stated controls. Distinguish the effect of selection from the value of edit information. |
| 3. Can Kev learn which steps need lookahead before acting? | C · [Critical decisions](#g-learning-when-to-look-ahead) | Train on signed paired gains. Test timing on held-out forks and deploy against matched timing rules. Bound any claim by the continuation, intervention allowance and measured costs. |

### Evidence for each comparison

| Claim | Decisive evidence | Inference to avoid |
|---|---|---|
| B · Pricing can eliminate the value of proposal information | Change only the execution price on the same LeadingOnes offers. Verify zero and positive value regions. | A screening result predicts live campaign gain |
| C · The preferred action changes with horizon | Enumerate one-step and terminal optima in matched RLS and ToySGD controls. Test a frozen prediction in SGD-DL. | Knowledge of a function minimum supplies an optimal control policy |
| B · A forecast uses the current edit | Held-out skill over task and matched context, with an alignment ablation | SFT beating initialization is sufficient |
| B · The information changes valuable decisions | Common-state direction, switch rate and paired audited utility under fixed execution or a price | Fewer runs alone are better |
| B · It improves a search | Fresh matched campaigns, independent terminal audits and actual costs | A favorable estimate against A2 isolates edit content |
| B · Forecast skill transfers to better policies | Vary the held-out population and outer selection criterion. Evaluate all three outcomes on independent data (§4F). | A development ranking or familiar task establishes broad transfer |
| C · We can anticipate a beneficial reversal | Locked pre-action recommendations and oriented outcomes from both continuations | Counting observed sign changes after the fork tests the prediction |
| C · Kev can locate decisions worth extra computation | Predict signed gains before invoking lookahead, test paired branches and then deploy under the same allowance (§4G). | A large action gap alone justifies intervention |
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

### Parallel experiments and budgets

**R1-BC-PARALLEL-DEC19 · 19 December 2026.** The author authorized parallel work, additional
compute and execution of these three studies. The operating limits below implement that decision.
This order supersedes the wait for §4A in Local -70, the desk-only limit for the SGD-DL pilot
and the D.3c scheduling deferral. It preserves the three questions, all prior attempts and closed
reads. Start independent engineering now. Each evidence stage proceeds on its own merits.

| Work | Where to run | New allocation | First action |
|---|---|---|---|
| B §4A · running | deepthought2, existing L40S pair and CPUs. Existing deepthought copy and Mac relay | No change to R1-B-4A-CONFIRMATION | Keep -63 running, monitored and blind. Preserve its audit, release, storage and leases. |
| B §4F · four policies | NEMO2 H200 first. TOpAS A100 fallback. Use an independently qualified configuration | 2 GPU-h engineering, 2 GPU-h for both refits, 260 GPU-h for campaigns, 48 CPU-h for audits | Compute submits a bounded dual-service test. Local implements the deployment and Science fixes the design from -70 in parallel. |
| B D.3c · harder tasks | TASL-7 proposer and TASL-2 worker plus A5, both RTX 4090 | 128 GPU-h across both cards including engineering and audits, 144 production campaigns | Repair and recheck the Linux test failure on TASL-7. Check TASL-2 connectivity and environment independently. |
| C §4E · SGD-DL | One free TASL-7 RTX 4090 lease | 2.25 GPU-h total including restoration and up to 64 development roots | Local implements the v1.1 wrapper. Compute stages training files and measures two restoration roots. |

**Scheduling and charges.** The additional GPU ceiling is **394.25 GPU-h**. Charge actual held
card-seconds across devices, including staging on leased cards, failed starts and retries. One hour
on two cards consumes two GPU-h. No pooling between allocations or borrowing from §4A. Keep a
ledger per line with job ID, attempt, host, resources, committed and spent time, remaining allowance,
and receipt path. Reconcile active reservations before each submission. Fit the next complete unit
and recovery allowance within the balance. Stop admitting work on uncertainty or insufficient
balance. Preserve incomplete units, report the gap and never select a smaller sample after seeing
outcomes. Time limits protect resources only. A timeout cannot assign a scientific result.
Use the tighter of these limits and the approved stage limits. Record CPU, memory, storage, retries
and call bounds in each card. No paid API or external cloud purchases.

Use separate directories, seeds, locks, ports, services and failure records. Reserve deepthought2
for -63. Use deepthought for its copy and scheduler submission without taking its reserved resources.
Use dual-v100 for eligible CPU checks and offline work, and GPU1 for compatible small checks
within the relevant allowance. Keep GPU0 for the desktop. Use the Mac for dispatch, synchronization
and short CPU analyses. Before moving a paired audit, verify the approved environment and
cross-host equivalence. On TASL-7 overlap only disjoint resources. Release the SGD-DL card at a
complete root boundary for a ready D.3c pair. A missing TASL-2 does not hold up C or §4F.

#### B §4F deployment

Use the [four-policy proposal](https://github.com/dowlingwong/Agent_paper_B/blob/bed87780b82c6fa652f84c125965600e560c356a/reports/20261219-70-paperb-4f-four-policy-preparation.md)
with this order replacing its scheduling and cost assumptions. On **new starts** compare
Kev-Decision and Kev-Pred, with fitted LADDER and History-only on the same starts. Exclude the
§4A pilot, confirmation and D.3 rosters. Verify seed and configuration separation. Keep all four
policies of each start on one hardware class with the same proposer. Freeze the primary difference,
precision, analysis, sample size and missingness before launch. The planning envelope is at most
364 starts, 1,456 campaigns, 20 runs and 80 manager calls per campaign, and 50 audit fits per
start (18,200 maximum). At 203–364 starts the L40S estimate is 145–260 GPU-h before retries.
Measure throughput and reserve headroom for the chosen hardware before committing. The larger
worst-case estimates in -70 do not expand this allocation. If the design cannot fit, report the
feasible precision to Science before any evidence run.

1. Check live HTCondor offers including CPUs, memory, disk, remaining duration and container support.
   Use a new isolated submit directory and job ID. Verify assigned devices, pinned binaries, model
   digests and read access inside the job. Stage approved files into TOpAS explicitly. Never assume
   shared ETP mounts. A queued job is distinct from an allocation or a passing test.
2. Keep §4A's two-device validation intact. Use a separate §4F configuration for one-card operation.
   On synthetic prompts load the Gemma proposer and Kev service together. Verify binding to the
   assigned device, forecast validity, repeatability, service isolation, peak memory under representative
   context, sustained latency and teardown. Check storage and recovery at a complete start boundary.
   Test the fallback independently when needed. Change hardware only under the stage's matching rules.
3. Run the two locked refits and paired search under their approved scope. Collect complete four-arm
   starts with paired ten-seed audits. Preserve rejected attempts and all outcomes. Never add arms,
   analysis reads or files to §4A. Do not wait for its result or use it to pick the comparison.

**19 Dec deployment checks.** Apply [design v2](https://github.com/dowlingwong/Agent_paper_B/blob/07bdc78c5b6f8db4c8e402ce256a00905c941b25/reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md)
and [Compute -75, addenda 4–6](https://github.com/dowlingwong/Agent_paper_B/blob/07bdc78c5b6f8db4c8e402ce256a00905c941b25/tasks/compute/20261219-75-h200-single-card-dual-service-test.md).
Check both sides of the match with a concrete dry-run job and the raw slot advertisement.
A standalone HTCondor `Start` can be undefined when the expression depends on `TARGET`.
The [TOpAS check](https://github.com/dowlingwong/Agent_paper_B/blob/055b868c630a3e618e607b517b9b19c97e5ca8af/reports/20261219-13-a100-match.md)
matched one A100, 3 CPUs and 65,536 MB of RAM. Recheck live resources at submission.
Transfer pinned input files explicitly. For the corrected A100 probe use the
[verified v3 bundle](https://github.com/dowlingwong/Agent_paper_B/blob/18959959df02744ebc3e34d0c1e7d1d2edbf539c/reports/20261219-16-a100-repair.md).
Immediately before submission re-read the current task and verify the submitter, attempt ledger,
manifest and card assignment checks against that revision. Record the attempt before submitting.
Keep the first two attempts and charge all allocated time. The pilot's CUDA library contains only `sm_89` kernels.
For A100 engineering use the [Track P v2.2 GPU image](../reports/trackp_v22_20261123/V22_BUILD_20261124.md)
whose [build recipe](../../../r1/scripts/htcondor/docker/Dockerfile) includes `sm_80` at llama.cpp
`620d2225c`. Keep both model digests fixed. Record executable and CUDA library hashes, image digest
and service arguments. Qualify isolated and shared service replays before research use.

Prespecify representative timing inputs, arm weights and overheads. Let `c` be measured GPU-hours
per campaign on that one configuration. Freeze `N = 7 × min(52, floor(260 / (30.8 × c)))` before
exposure. This reserves 10% over the projected cost of four campaigns per start. Require two or
more starts per task or return to design review. Keep the primary comparison descriptive at every N.

**20 Dec · B4F-SEGMENT-20 (owner).** The [decision](https://github.com/dowlingwong/Agent_paper_B/blob/6cf63df27a7c4753469a8752b48862970c16fc00/reports/20261220-owner/OWNER_DECISION_B4F_SEGMENT_20.md) applies to development work only. It releases no changed protocol and no shared GPU production run.

- **Primary.** Keep the equal-task paired audited terminal gain K − P: four arms on matched starts, seven tasks, shared audit seeds, and every decision, proposal, worker, token, retry and scoring rule. 20 runs, 80 calls and 1,024 proposal tokens are ceilings; never pad calls.
- **Endpoints and proofs are separate.** Scientific endpoints are kept apart from the containment and timing proofs in the runbook, the code paths and the reports. Timing proofs keep their hard deadlines. Elapsed time or a partial trajectory is never read as scientific gain.
- **Clocks.** The 3,600 held-GPU-second watchdog and the 600 s worker cutoff are traced and fixed separately, with which clocks include waiting, acquisition, teardown, audit and retries. Finite stop, release, settlement and total-liability limits stay. A resume cannot reset allowances or hide a timeout. The worker limit is not silently relaxed, and failure semantics do not change.
- **Decision-boundary checkpoint (priority).**
  - **Pause:** only after an entire decision is durably committed, with no pending send, worker, update or audit.
  - **Atomic checkpoint:** all identity, the context and history, search and selector state, random streams, caches or a verified reconstruction, pending IDs, counters, charges, audit and STOP state.
  - **Resume:** release our own resources, reconcile once, and resume only the next uncommitted decision. A completed operation is never replayed.
  - **When unsure:** STOP and reconcile on ambiguity, corruption, stale identity or conflicting ownership. A terminal STOP is never overridden.
  - **Trigger:** prospective and outcome-independent.
  - **What it cannot fix:** mid-decision interference that changes an outcome cannot be repaired by rolling the decision back.
- **GPU use.** Exclusive GPU use only for timing-dependent tests. Scientific stages need demonstrated insensitivity, site permission, headroom, safe yielding and owned-only cleanup under B4F-SHARE-1. The current isolation rules stay until the amended stages are verified.
- **Evaluation.** First on released, unsealed CPU fixtures: uninterrupted versus fresh-process split runs for K, P, L and X with identical inputs and seeds, covering pauses, boundaries, slowdown, duplicate resume, interrupted writes, in-flight loss, deadline, OOM, audit and STOP. Report the first divergence, missingness, incremental costs, negative tests and order effects. Independent technical review and Science review come before any execution change. CPU agreement alone does not prove GPU equivalence.
- **Assignments.** Local -83 (checkpoint), Compute -75 add. 133 (clocks, alongside add. 132), Science `20261220-4f-segment-checkpoint-criteria`. No GPU release, additional spending, Ada contact, reservation or new GPU proof. The 01c/02c IDs, old results, caps, §4A and D.3c are unchanged.

**20 Dec · B4F-A100-20 (owner).** The [decision](https://github.com/dowlingwong/Agent_paper_B/blob/dd326ebec2ba924770fd840baf46876ed2a9ce13/reports/20261220-owner/OWNER_DECISION_B4F_A100_20.md) replaces the single-lane-only placement restriction for independent starts. The scientific target, decision budgets, order balancing and the B4F-SEGMENT-20 recovery criteria stay.

- **Routes.** TOpAS HTCondor A100 through the existing DeepThought submit route, with Ada kept as fallback. Ada-specific proofs are not carried across platforms, and single-use attempts are not duplicated.
- **Placement.** Multiple cards may process distinct starts concurrently. All four arms of a start stay on the same validated hardware and runtime. Assignment is prebound independently of outcomes. There is one durable atomic claim per start across both routes, and no pooling of platforms without Science's acceptance of comparability. Queues, pending submissions, leases, receipts and charges are reconciled before any recovery or route switch.
- **Caps.** No budget increase. Each cap is enforced globally across all lanes and sites:
  - engineering 64.096111 GPU-h displayed (exact seconds govern);
  - production 260 GPU-h;
  - refits 2 GPU-h;
  - audits 48 CPU-h.

  The worst-case outstanding liability is reserved atomically before dispatch. Actual charges are counted once. No new retry, double reservation or borrowing.
- **Protection.** Use only eligible capacity, without displacing users. §4A jobs, services, storage, the relay and transfer headroom are protected. No administrator contact.
- **Launch.** Once the applicable stage passes Science and the existing technical, PLAN, resource and isolation checks hold, it launches within scope without another routine owner vote, and eligible lanes are refilled as capacity permits. A STOP is never bypassed. Design review is distinct from stage acceptance.
- **Checkpoint.** The first scheduled Coordinator review on 24 Dec 2026 (Berlin) records an internal checkpoint, as [registered](https://github.com/dowlingwong/Agent_paper_B/blob/dd326ebec2ba924770fd840baf46876ed2a9ce13/reports/20261224-checkpoint/CHECKPOINT_REGISTRATION.md). It is a review, not a STOP.
- **Assignments.** Compute -75 add. 135 (A100 migration), Local -83 add. 2 (lanes, eviction, aggregate admission), Science `20261220-4f-a100-multicard-review`.

**20 Dec · B4F-PLACEMENT-20 (owner).** The [approval](https://github.com/dowlingwong/Agent_paper_B/blob/d2054c204e3208b8ba0e63ba296afcd0d58122ca/reports/20261220-owner/OWNER_APPROVAL_B4F_PLACEMENT_20.md) sets the §4F resource allocation. It follows B4F-NOCONTACT-20: both administrator inquiries are held, the extra 0.375 GPU-h is deferred, and there is no A100-Q submission.

| Resource | Use | Never |
|---|---|---|
| TASL-7 RTX 4090 (owner reports exclusive use) | Preferred dedicated host for the GPU watchdog, containment and lightweight recovery checks. Non-invasive preflight and scoped preparation now (Compute -75 add. 145) | The two-service production stack: the co-resident peak of 30,709 MiB exceeds 24,564 MiB |
| CPU cluster | Authorized long simulations, fault injection, recovery equivalence. Local owns the checkpoint implementation (-83 add. 9); Compute owns remote scheduling and accounting | — |
| Ada RTX 6000 | Primary for production, parallel across independent starts | Using Ada-only attempts elsewhere |
| HTCondor A100 | Approved expansion or fallback | Pooling without an accepted comparability bridge |

Eligible work is dispatched as soon as its gates pass, with no further routine placement vote:
- Science, technical, PLAN, identity, isolation and budget gates;
- Science's disposition of host-specific checks comes through review `20261220-4f-isolation-reassessment`.

Placement alone does not transfer proofs, replace W2 or unfreeze held stages. No new budget, borrowing, administrator contact or interference. §4A stays protected, and the 24 Dec review stands.

**Starts and gates at 20 Dec 21:10 CET.** **No §4F start has run.**

| Item | Status | Open gates |
|---|---|---|
| TASL-7 preflight (non-invasive) | **Authorized now** | Compute's access route to TASL-7 is to be verified |
| TASL-7 GPU watchdog/containment checks | Held | Science disposition (pending review), technical clearance, PLAN row, fresh identities, verified isolation, a budget line within the existing caps |
| Ada 01c/02c, 3b–6b, long pair | Held | Exclusive capacity (reservation request held), pre-receipt prerequisites |
| Ada production, A100 | Held | All proof stages, deployed equivalence, the §4F evidence stage |
| CPU checkpoint work | **Running** | Local -83, Compute -75 add. 140–142 |

**20 Dec · B4F-TOPAS-1350-20 (owner).** The [decision](https://github.com/dowlingwong/Agent_paper_B/blob/f25c5ad8955585aa96ecceb8f378aa9f05e56cb6/reports/20261220-owner/OWNER_DECISION_B4F_TOPAS_1350_20.md) and the [allowance](https://github.com/dowlingwong/Agent_paper_B/blob/f25c5ad8955585aa96ecceb8f378aa9f05e56cb6/reports/20261220-allowance/B4F_TOPAS_1350_ALLOWANCE.md) are published. **TOpAS A100 is the primary §4F execution route, and Ada is retained.** This supersedes the earlier placement order, the A100-Q funding deferral and the blanket no-submission hold, for cleared stages only. No administrator contact.

- **Allowance:**
  - +1,350 GPU-s once, for A100-Q. The engineering cap goes from 230,746 to **232,096 GPU-s**.
  - Free 90.746 + 1,350 = 1,440.746. The earmark is `a100q-01-entry` 720 s, then `a100q-02-vacate` 720 s (single-use, stage-ordered), which leaves 0.746.
  - No double debit, borrowing, retry or release of the protected reserves.
- **Science:** staged decisions in `20261220-4f-topas-wholecard-staged`, covering scheduler exclusivity, practical isolation, continuity, A100-Q qualification and the production sequence. Snapshots and history are observations, not enforcement.
- **Compute -75 add. 151:**
  - the ledger line;
  - A100-Q rev 3: both ads, site and model pin, `+RequestWalltime`, full device assignment, short UUID, no `+RequestGPUMemoryMB`, eviction, release, accounting and containment checks;
  - **NEMO2 L40S and H200, CPU-only preparation**: no `/ceph/srv` dependency, no GPU tests, no A100-Q funds;
  - W2 CPU work continues.

  Compute's sandbox has no DeepThought route, so the Coordinator submits Compute's exact frozen payload through the existing authorized route.
- **Local:** -83 add. 11 (the checkpoint, now with TOpAS eviction) and -80 add. 50 (independent A100-Q checks before any submission).
- **Dispatch:** on each applicable Science acceptance, plus the technical, PLAN, unique-identity, isolation, budget and live-capacity checks, with no repeat owner vote. Qualification is not production approval. Both long GPU proofs stay binding. §4A has priority, and the 24 Dec checkpoint stands.
- **Starts at 22:05 CET:** **none.**

#### B D.3c recovery

Retain the [prior Linux STOP](https://github.com/dowlingwong/Agent_paper_B/blob/10d9b4a3f0e2641b83940f73ce5fedf4100b6c08/reports/20261215-10-linux-receipts-b-stop.md).
Reproduce the timestamp false positive, test a structured comparison with positive and negative
fixtures, and obtain clean matched Linux receipts on the corrected version. Check leases, watchdog,
interpreter and dataset pins. Reuse the [engineering measurements](../reports/d3c_smoke_20261215/D3C_144_CAMPAIGN_PROJECTION_20261215.md)
for CIFAR-10, FashionMNIST and Breakout MinAtar. Preserve the CIFAR worker reserve and separate JAX
environment for Breakout. Verify the two hosts together before the first production unit.
Keep the descriptive 36 starts × A0/A2/A3/A5. The [audit-inclusive projection](https://github.com/dowlingwong/Agent_paper_B/blob/00c39fa2d78d828b703790a453da0d0b57f838e7/reports/20261219-76-d3c-stage-record/budget.json)
corrects the initial 80 GPU-h scheduling allowance on 19 Dec. The 77.68 GPU-h covers search alone.
Allow 33.8642 GPU-h for distinct audit trees with both leases held, giving 111.5442 GPU-h
before engineering and recovery. The **128 GPU-h** limit leaves 16.4558 GPU-h for those
costs. Keep the prior 13.564692 GPU-h smoke on its historical ledger. Reserve both cards
whenever both are held. Do not rely on identical outcomes to reduce audit costs.
The 167.6042 GPU-h stress case exceeds the cap. Before each four-arm start update projected
costs from elapsed time only. Stop if the remaining full unit and recovery cannot fit.
Preserve incomplete evidence and report the gap. Do not drop starts or draw from another line.
The historical 150 GPU-h reporting line grants no additional budget. Keep the prior smoke separate.
Resolve the STOP on a fresh attempt and obtain the production stage decision and launch note.

The [TASL-7 Linux rerun](https://github.com/dowlingwong/Agent_paper_B/blob/e723372621d7aaadd442c08e7f554f1d92735a62/reports/20261219-12-d3c-release.md)
was attempt c. Its [terminal receipt](https://github.com/dowlingwong/Agent_paper_B/blob/00c39fa2d78d828b703790a453da0d0b57f838e7/reports/20261219-75-76-status.md)
passed with zero new failures after the pre-existing R1-D3C-M9-RACE-EXCLUSION. Retain the raw
67 and 68 failure counts and both earlier attempts. Recheck TASL-2 connectivity and both leases
before GPU work. Update stage pins and the budget file to the limits above before dispatch.

#### C SGD-DL pilot

Follow [DACBench v1.1](../proposals/DACBENCH_DEFINITIONS_20261215.md#c--sgd-dl-checkpoint-forks).
Use only CIFAR-10 training batches in canonical order, 45,000 for training and 5,000 for validation.
Deny test loading. Hash the split and pin deterministic FP32, seeds, optimizer and sample order.
Publish the prediction digest before computing any validation map. Keep engineering roots out of
the development sample. Use one root per prefix rate and compare all three epoch-six actions from
the uninterrupted checkpoint and two fresh restores through epoch ten (100 epoch units total).
Stop on any state, tensor, batch, loss or sibling mismatch. Record timings and peak memory.
After restoration passes, use up to 64 new development roots balanced between the two prefixes,
with the exact count fixed before the run. Check support, rank, divergences and failures with the
v1.1 rules. Report only pilot feasibility and development results. No held-out evaluation, larger
collection, new autoresearch forks or trajectory training under this allocation.

The [restoration receipt](https://github.com/dowlingwong/Agent_paper_B/blob/320e28a9167d85dd3e86aa478036539a74fb7074/reports/20261219-09-sgddl-receipt.md)
records 100/100 epoch units on the TASL-7 RTX 4090, with 0.017873252 GPU-h charged.
Start the development ledger at 2.232126748 GPU-h remaining. Reuse this qualification for the
verified implementation and environment. Report any pin changes before relying on it.

**Dispatch.** Coordinator publishes the changed cards immediately. Compute owns submissions and
recovery. Local owns implementation and affected tests. Send ready records to Science independently.
For each evidence stage bind execution, scoring, specified reads, reporting and publication in one
Science ACCEPT and PLAN entry, then launch and collect automatically within those limits. No repeat
budget vote within scope. Reuse the existing watcher and [batch procedure](BATCH_EXECUTION.md).
Log the next clearing event for an unavailable host or failed dependency and continue the other lines.

### Research scope and resource priority

**R1-BC-ICML-FOCUS · 16 December 2026.** Freeze new directions until the author changes
scope. Apply this rule to every priority table and follow-up below. For each proposed block,
identify which of the [three questions](#the-three-research-questions) it answers and what
comparison or evidence gap it resolves. Leave unrelated ideas off the queue. Use existing
cards and stage records. This adds no approval step.

- **Paper B first.** After restart, start the grouped development audit, matched §4A design,
  M1 feasibility and manuscript evidence table in parallel. Protect equipment and service time
  for feasible paired starts, independent terminal audits and reproduction. Report separately
  whether edit information improves RPS over the task prior and matched context, changes
  priced actions under a fixed rule, and improves the whole search. An unchanged action or
  worse terminal outcome is informative. Keep L1 first. No additional teacher, task or sweep
  is a prerequisite.
- **Paper C in parallel.** Except for the separate SGD-DL pilot above, advance the reduction conditions, counterexamples and small exact
  checks of horizon dependence and critical decisions. Use spare CPU first. Before assigning
  a low-cost block, check that it fits outside B's current and planned GPU, CPU, inference,
  storage and audit commitments. If uncertain, keep C on theory and defer that block. Finish
  any active protected work safely. Do not start another C block that would delay B. Defer
  large SGD-DL runs, M4 collection, Kev training and trajectory RL while B has priority.
- **Additional machine.** Use the [dual V100 checks](../../../canon/COMPUTE.md#dual-v100-qualification)
  before counting capacity. Once verified, try B's cleared CPU work and single-card development
  checks first. Preserve existing host pins and paired hardware requirements. B can proceed
  on other qualified hosts without waiting for this machine.

### Paper B submission priorities

Apply [R1-BC-QUALITY-EXPANSION-DEC23](#quality-first-six-experiment-expansion) and [R1-BC-PARALLEL-DEC19](#parallel-experiments-and-budgets) alongside this table.
Where they conflict on `D.3c` deferral, `SGD-DL` held-out collection, `2×2` execution or `§4F` sizing, the 23 December expansion governs.

#### Quality-first six-experiment expansion

**23 December 2026 · R1-BC-QUALITY-EXPANSION-DEC23 & R1-BC-QUALITY-X2-X1-DEC23.** Dedicated ceilings: **100 GPU-h and 100 CPU-h** across core items **E1–E6** (~90.5 GPU-h and ~25.5 CPU-h projected) plus **125 GPU-h and 30 CPU-h** across stretch-approved items **X2 and X1** (~115.0 GPU-h and ~22.0 CPU-h projected; combined ceiling **225 GPU-h and 130 CPU-h**), separate from `§4A`. Never disturb `deepthought2` while `R1-B-4A-REPEAT-1878` finishes the single terminal audit and `local-60` single-use release. Every Tier 3 stage (`E2–E6`, `X2`, `X1`) follows [R1-BC-THREE-TIERS](../../../canon/SCIENTIFIC_AUTHORITY.md): one pinned stage record and Science `ACCEPT` before exposure, bounded execution, and one Science `result` verdict. Right-size `§4F` at the 24 Dec checkpoint (`N <= 84` starts, `<= 60 GPU-h`, or retain its offline replay conclusion) so `E3–E5`, `X2` and `X1` never wait behind a 260 GPU-h near-tie run. Schedule **X2 before X1** once `E3–E5` are underway.

| ID & wave | Owner | Experiment / revision and scientific gap closed | Budget (GPU-h / CPU-h) | Protocol and acceptance boundary |
|---|---|---|---:|---|
| **E1 · Wave 1/2** (Slide 3 loss severity & root cause) | Local / Compute → Writer | **Exact C1 & L1 negative-keep breakdown, parameter attribution and incumbent-poisoning replay.** Replaces the `[0, 171]` bound with exact counts, loss magnitudes and downstream poisoning cost. | `0` / `~2.5` (cap `3.0` CPU-h) | Under `R1-C1-SEVERITY-READONLY`, run one hash-pinned, read-only aggregate pass (staged off `deepthought2` or post-§4A; zero edits to `c1_rates.json` or registered intervals) on Sweep 1/2 C1 audited tables (including Sweep 2's 520 keeps) and cleared L1 dev increments (`increments.jsonl` `ab772e7b…`, 2,141 rows). Report five-class counts (`d <= -delta_n`, `-delta_n < d < 0`, `d = 0`, `0 < d < delta_n`, `d >= delta_n`), 10-seed audit-SE separation of statistically clear drops (`t < -2`) from near-zero audit noise, `B/H/M/U` in raw pp/AUC and `sigma_d`, top 1%/5%/10% harm concentration, and edited-parameter-family × search-phase cross-tabs. On 15–20 severe dev false keeps, restore the pre-keep snapshot, force `discard` under matched streams and measure terminal incumbent-poisoning loss. |
| **E2 · Wave 2** (Slide 4 & 9 PriorBand decay) | Science → Compute → Writer | **Offline phase calibration (`compute-68`) + closed-loop `A2-PriorDecay` on 126 D.3 starts.** Tests whether decaying a static task prior fixes early stalling (Tabular) while retaining late noise filtering (Climate) without per-task `LADDER` tuning. | `~8.0` / `~3.0` (caps `9.0` / `4.0`) | Post-§4A, unpark `20261219-b-phase-prior-coverage` (`reports/20261219-68-amended-record/`, L1-only projection, `<= 10 CPU-min`) and score task prior, history-only, Kev, constant mixture and `(1-u) p_prior + u p_history` across thirds and 25%/75% quarters. Then freeze one zero-task-tuning closed-loop arm `A2-PriorDecay` (`u = charged_runs_spent / W`) and run all 126 D.3 paired starts (7 tasks × 18 starts, Gemma 31B proposer, `W = 20`, 80 calls, 10-seed paired audits) against released `A0`, `A2`, `LADDER` and `A5`. |
| **E3 · Wave 2** (Slide 9 & joint B+C attribution) | Local → Compute → Science → Writer | **Same-backbone `Kev-4B-NoEdit` ablation + paired `2×2` E2 fork (`Edit Visibility × Lookahead`).** Removes the 4B-LM vs. 7-feature-table capacity confound in `§4A` and executes [PAPER_BC_PLAN](../../../canon/PAPER_BC_PLAN.md) Q3. | `~16.0` / `~6.0` (caps `18.0` / `7.0`) | Fine-tune and calibrate `Kev-4B-NoEdit` on the identical Qwen3.5-4B base, 1,904-example folds, SFT schedule and temperature fit as `Kev-4B-Full`, redacting only candidate edit text (~3 GPU-h; verify invariance to edit substitution). Evaluate offline on `C3`/`L1` (940 and 535 non-exact-match subsets), then run the [paired `2×2` E2 protocol](PAPER_BC_PREDICTION_PLANNING.md#2-first-experiment-to-add) (`00, 10, 01, 11` with frozen dev continuation estimator) on 140 fresh T0 roots (20/task, 280 restored branches, 10-seed audits, ~13 GPU-h). |
| **E4 · Wave 1/2** (Slide 13 real neural lookahead) | Local → Compute → Science → Writer | **Prospective `CIFAR-10 SGD-DL` multi-stage Q2 forks + Q1 online timing.** Converts the 64-root feasibility pilot (57.8% epoch-6 vs. epoch-10 LR reversals) into prospective held-out neural evidence. | `~4.5` / `~3.0` (caps `5.5` / `4.0`) | Expand dev roots across checkpoints `epoch in {3, 5, 7}` and prefix rates (testing L1 and L2 stage transfer), fit capacity-matched immediate-loss and terminal-loss predictors plus a Kev trigger (`test_batch` never staged), lock predictions before branching on **192 fresh held-out CIFAR-10 roots** (~2.0 GPU-h) and report paired terminal validation loss and accuracy pp. Then run a 12-epoch, 3-checkpoint (`epochs 3, 6, 9`), 1-call allowance Q1 online timing comparison on **128 fresh roots** (~2.5 GPU-h) against always-myopic, first-checkpoint, random-call and tuned static schedule. |
| **E5 · Wave 2** (Overall scale critique on harder tasks) | Compute → Science → Writer | **Streamlined T1 code-editing closed-loop benchmark (`D.3c-Core`).** Tests whether multi-line GPU code edits on deep learning / RL workloads show larger effect sizes than saturated 1-parameter T0 tables. | `~46.0` / `~7.0` (caps `48.0` / `8.0`) | Reuse the passing Linux `attempt c` fix (`reports/20261219-12-d3c-release.md`). Drop redundant tree arm `A3` to run **3 core arms (`A0` default, `A2` task/history rule, `A5` Kev-4B)** across **24 balanced starts** (8 each on `mlab_cifar10`, `mlgym_fmnist`, `mlgym_breakout_minatar` = 72 campaigns + 10-seed paired GPU audits) on verified TASL-7/TASL-2 or qualified A100/Ada cards. Report both `sigma_d` and raw accuracy pp / RL return. |
| **E6 · Wave 2** (Scarce vs. abundant budget regime) | Local → Compute → Science → Writer | **Focused budget-regime interaction (`§4B-Core`: `W = 5` vs. `W = 40`).** Tests whether Kev skip-screening shines when runs are scarce (`W = 5`) and noise-filtering compounds when runs are abundant (`W = 40`). | `~16.0` / `~4.0` (caps `18.0` / `5.0`) | Follow [§4B](#b-does-the-value-change-with-budget) on 7 T0 tasks × 12 fresh paired starts for 3 arms (`A0`, static prior/`LADDER`, `Kev-4B`) with `W in {5, 40}` announced at launch (80-call cap, randomized order, 10-seed audits; compare alongside `W = 20`). Primary estimand: predeclared `(Y_Kev - Y_static)_40` and `(Y_Kev - Y_static)_5` contrasts and interaction. |
| **X2 · Wave 2/3** (`L3` zero-shot unseen tasks & `M3` stronger proposer) | Local → Compute → Science → Writer | **Zero-shot unseen-task transfer (where per-task `LADDER` tuning is unavailable) + `Nemotron 3.5 Lightning` proposer transfer.** Tests the primary deployment regime where target-task dev thresholds cannot be pre-tuned and stronger proposals escape the 65% near-zero trap. | `~55.0` / `~12.0` (caps `60.0` / `15.0`) | **(X2a · `§4F L3` LONO zero-shot, ~32 GPU-h):** Verify zero target-lineage overlap (grouping `breast-w` and `wdbc`) across leave-one-node-out `Kev-4B` refits; run 7 tasks × 18 fresh starts comparing `Default A0`, `Source-Pooled Static Threshold` (zero target-task tuning), `A2-PriorDecay` online adaptation and `LONO Zero-Shot Kev-4B` (plus optional equal-budget 3-root few-shot calibration; 10-seed audits). **(X2b · `§4H M3` proposer transfer, ~23 GPU-h):** Qualify `Nemotron 3.5 Lightning` edit diversity/near-zero share, then run 7 tasks × 12 fresh paired starts comparing `Default`, `A2-PriorDecay`, `Gemma`-trained `Kev-4B` and size-matched mixed-source `Kev-4B`. |
| **X1 · Wave 3** (End-to-end `2×2` closed-loop factorial) | Local → Compute → Science → Writer | **Full end-to-end `2×2` closed-loop trajectory deployment (`Edit Visibility × Lookahead Planning`).** Eliminates `E3`'s fixed-continuation limitation by allowing each policy's early choices to shape subsequent incumbents and LLM proposals through `W = 20`. | `~60.0` / `~10.0` (caps `65.0` / `15.0`) | Reuse frozen `Kev-4B-NoEdit`, `Kev-4B-Full` and the `E3` continuation corrections (`00, 10, 01, 11`). Deploy all four controllers from step 0 on **7 T0 tasks × 24 fresh paired starts** (`168` starts = `672` campaigns at `W = 20`, 80 calls, disjoint from `D.3`, `§4A`, `§4F`, `E3` and `X2`, with 10-seed terminal audits). Primary contrast: end-to-end factorial interaction `(Y11 - Y10) - (Y01 - Y00)`, four simple effects (Holm-adjusted), and divergence from `E3`'s single-fork estimates due to trajectory state shift. |
| **Closeout · Wave 1/2** (Writing, unblinding & slides) | Writer / Compute / Science | **Paper C `decomposition.tex` scale clarity, 11-slide dual-unit standalone deck, and `§4A` 114-field unblinding.** Closes standalone readability and scale interpretation immediately. | `0` / `< 0.5` | Wave 1: add `m = j/192`, `|C_t| <= 6/192`, 52/68 non-reversing explanation of `G_full = 0.00147344` and `Share of obs.` (`56.41%`) column to `decomposition.tex`; draft the 11-slide standalone deck (`sigma_d` + raw pp/AUC side-by-side, `W/T/L` counts, observable-share bar chart, B+C merge table). Wave 2: immediately upon `R1-B-4A-REPEAT-1878` audit completion, run `local-60` single-use release, obtain the single Science verdict and fill all 114 Paper B confirmation fields. |

**19 December 2026 · R1-BC-EFFECT-SIZE.** Follow [§4I](#i-effect-sizes-and-information-limits)
and the issued cards below for new work. The queue includes the latest addenda. This order supersedes earlier priority examples for these
items only. Reuse accepted deliveries. A P0 item in C means first within C's spare capacity.

| Priority | Owner and card | Deliverable |
|---|---|---|
| P0 first | Compute -63 | Preserve the running §4A confirmation through its audit, single release and Science verdict. No supplementary analysis touches its inputs, services, leases, monitors, pins, time or budget. |
| P0 parallel | Local -65 → -66 | Reconcile C1 published counts, loss severity and missed opportunities. Then check concentration, task differences and the first identifiable divergence of 126 D.3 pairs. |
| P0 parallel | Writer -24 | Edit the formal B manuscript. Keep the two anonymous builds, eight body pages and blinded confirmation fields. Use §4I also for the C draft and for future reporting slides. |
| P0 within C | Compute -67, Local -72, Writer -25 | Reconcile the exploratory Q2 calculation and check the theoretical argument independently. Hold the numerical manuscript fragment for the evidence verdict. Yield immediately to -63. |
| P1 | Compute -68 → -69 | B phase diagnostic, then C signal reliability. Check coverage first and keep C on idle Mac CPU. |
| P1 | Local -70, Science | Reuse -64 to prepare §4F. Proceed independently of §4A on qualified resources within the new allocation and approved scope. |
| P2 | Local -71 | Design the independent critical-decision fork. No collection now. Defer teacher expansion and large label sweeps. |

Coordinator checks addenda and published reports before signalling. Publish a follow-up for Writer
as results become eligible. Send complete evidence proposals separately to Science without waiting
on unrelated rows. Work with released aggregates or cleared development inputs within each card.
This analysis order alone grants no remote job or restart. A missing input holds only its analysis.

**16 December 2026 · R1-BC-MODEL-STUDIES.** The following baseline table records the earlier design.
The pilot, §4F ranking, M1 screen and B LeadingOnes check are complete. Reuse the published
results with their limits. The live comparison is F versus X. The earlier donor option, sizing
steps and preflights below are historical for that study. Apply the [scope freeze and resource priority](#research-scope-and-resource-priority).
Preserve R1-SUBMISSION-MIN, R1-STEP-ORDER and
the single [Science role and three tiers](../../../canon/SCIENTIFIC_AUTHORITY.md). Priority
allocates resources. Tier controls how evidence is handled. A P0 diagnostic is still exploratory.

Use the [short evidence handoff](../proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md) as a
card index. The Mac Science adapter accepts 1–16 distinct pinned documents, at most 120,000
bytes per file and 145,000 characters in total. Pin the relevant short record and necessary
originals. The full PLAN ledger exceeds the per-file limit. This index adds no approval.

**Resource order.** The first input is the development support audit. Prepare the live contrast
and CPU stage while that audit runs. If GPU capacity is scarce, prioritize an eligible §4A block
over additional teacher runs. During its preparation, run M1 adapter checks and short development
batches on otherwise free devices. Never queue separate full sweeps for the four models. A stalled
adapter, D.3c repair or C fork cannot consume B's only viable execution slot.

| Priority | Lead | Deliverable and dependency |
|---|---|---|
| P0 · Reconcile | Coordinator | Reconcile the paused queue, actual holder, permitted clean slots, live jobs, attempts, stage digests and read ledger once. Verify the research commit contains these instructions and the published three-tier workflow before routing. Leave other people's work intact. |
| P0 · Data and decision test | Local | One cleared root manifest for §4A, §4F and §4H M1. Check selection overlap, action support, grouped folds and available locked forecasts. Report counts and gaps before fitting. |
| P0 · Primary evidence | Science | Prepare §4A matched information test and precision calculation alongside the data audit. Choose the supported comparison before fresh outcomes. Prefer aligned versus matched donor. If matching fails, document the history-only contrast and its different interpretation. |
| P0 · Offline comparison | Compute | With Local, qualify four adapters and run M1 on existing cleared development inputs. Compare the same edits and decision rules. Complete the §4F selector ranking alongside M1. Deliver available arms without waiting for a blocked adapter. |
| P0 · Independent policy test | Compute | After the §4A stage and its exact operations qualify, run the matched comparison from fresh starts with independent terminal audits. Use the existing frozen controller if new teachers are unready. Report all attempts and charges. |
| P0 · CPU controls | Local | Finish B's LeadingOnes launch inputs, preserve the prediction freeze and score only after clearance. Carry §4C proof and proxy checks in parallel. Neither a toy check nor an offline replay answers the live question. |
| P0 · Manuscript | Writer | Build the eight-page argument and evidence inventory from released C1, C2, the C3 gate and D.3 now available. Update each claim once Science returns a verdict. Preserve non-pass, uncertainty, costs and missing comparisons. |
| P1 · Incremental evidence | Science | If §4F finds stable action differences, cost its distinct four-policy comparison. Qualify M2 only for an informative teacher. Run a small M3 proposer pilot if its interface is ready. Allow C's separate CPU controls on spare capacity. |
| P2 · Extensions | Coordinator | Fit M3 transfer collection, §4B budget changes, autoresearch starting quality, Kev-Return, descriptive D.3c and low-cost SGD-DL or M4 design checks into capacity left by P0/P1. Reconcile any existing D.3c jobs and obligations first. No displacement of the B live test. |
| P3 · Conditional | Science | Keep earlier suggestions for additional teachers, differentiable bilevel optimization and Q3 training off the active schedule. Preserve Q3 eligibility and the scope freeze. |

**If only one new B campaign fits**, spend it on the §4A test when support and precision permit.
If infeasible, retain the failure reason and choose a feasible §4F comparison on its own merits.
If neither is defensible, report policy outcomes and the offline limits. Never convert selected
development data into test evidence or promise an effect before a release. A separate third
label sweep needs a demonstrated gap in coverage and its own costed design.

**Submission logistics.** [ICML dates](https://icml.cc/Conferences/2027/Dates) and
[author instructions](https://icml.cc/Conferences/2027/CallForPapers) give 14 January 2027 for
the abstract and 22 January for the full paper (23:59 AoE). Verify accounts, author list and
reviewer eligibility early. Prepare a complete title and abstract from supportable claims before
registration. Reserve the interval after registration for writing, checking figures, anonymity
and reproducibility. Dates guide manuscript planning only. They never alter sample sizes, end
attempts, unlock reads or grant submission authority.

### Work order for 15 December

**Completed DACBench handoff.** R1-B-LEADINGONES-VERDICT and the
[17 December C controls](../reports/paperc_exact_controls_20261217/score/REPORT.md) supersede
the launch instructions in this paragraph. Retain them only as the preparation record. The [v1.1 design](https://github.com/dowlingwong/Agent_paper_B/commit/11c9cdf358bc1b473719d299a9403b77427c143d)
and [shared kernels](https://github.com/dowlingwong/Agent_paper_B/commit/bd750dd1ec63ec52003b0bdf188c0b6a7f18e7b7) reached main.
These are design and engineering milestones. Reuse the two held cases after reconciliation.
Start with the [B CPU preflight](../proposals/DACBENCH_B_CPU_PREFLIGHT_20261216.md).
Local verifies the candidate and independent engineering checks. Compute binds the actual host,
output path, solver, outstanding commitments, assignment metadata and remaining allowance.
The Mac tests and ledger cover engineering only. Keep the CPU stage blocked until the complete
manifest and exact launch decision are in place.
Science checks the combined stage once. Link the retained B and C case digests to separate new
versions in the single queue. A legacy ID cannot be submitted again. Keep the two stages separate.
Publish the prediction digest
before any validation map. Follow [§4E](#e-dacbench-controls-and-transfer) for scoring.
A blocked D.3c runner or unavailable host does not block this work.

C1 and the primary gate read are complete. Preserve R1-GATE-PRIMARY-READ-COMPLETE (non-pass)
and R1-PAPERC-Q2-FREEZE-STOP (digits). Keep completed reads closed.

### Generalization and critical decisions

Use [§4F](#f-generalization-and-outer-model-selection) for L1–L3 and the Kev-Pred, Kev-Decision
and Kev-Return selectors. Use [§4G](#g-learning-when-to-look-ahead) for C's exact gap check,
paired Q2 labels and Q1 deployment. Science specifies the comparisons, Local implements the
split and leakage tests, Compute runs eligible blocks and Writer reports each population separately.
The [four model studies](#h-four-experiments-on-model-choice-and-teaching) reuse this work.
No second design queue, per-root review or repeated sign-off. The December snapshots below
document earlier procedures and confer no authority.

### Historical work order (12 December)

**Historical snapshot.** Use the 16 December priorities above. The following steps describe the
gate and C1 procedures at that time.

Snapshot at research main `70ba7fce` and coordinator `62d5eb5f`. Consult the current
[decision list](https://github.com/dowlingwong/Agent_paper_B/blob/coord/coordinator/AUTHOR.md)
before action. The existing publication hold takes precedence over routine publication instructions.

| Priority | Owner | Deliverable and condition to advance |
|---|---|---|
| P0 in parallel | Coordinator + Local + Compute | Close the release deviation, demonstrate the gate reader on synthetic fixtures, obtain review, then perform only the authorized one-time read. Independently resolve the C1 dependency change. See below. |
| P0 in parallel | Writer + Science | Reconcile the standalone draft with the reviewed A4 text, pending D.3b and E-SYN edits, HPO references and diagnostics. Deliver the argument, figures and discussion in §3. Use only released aggregates. |
| P1 design | Local + Science | Write a matched comparison for §4A and numerical plus empirical checks for §4C. First deliver data availability, simulation, precision and cost, including a way the prediction could fail. |
| P1 supporting work | Compute + Local | Complete D.3c smoke preparation. Run the engineering smoke only after its own signature and runner checks. Keep it separate from a real T1 launch. Review §4B feasibility and prepare only aggregate checkpoint diagnostics. |
| Parallel Q2 design | Science | Return the digits specification with the added controls, support and precision assessment in §4D. New collection follows both B milestones, resource review and its own authorization. |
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
   coverage and failure counts. Use compact tables if a panel lacks data. For §4F, show one row
   per held-out population and selector. Mark unmeasured cells and keep development ranks separate.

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

The following designs postdate D.3. Give every new tier 3 comparison a dated, versioned specification with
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

**Implemented confirmation.** R1-B-4A-CONFIRMATION fixes F versus X on 329 new starts, with L as
the simple comparator. Use its frozen decision rules, including the ±0.20 task-SD region, and
its sole authorized release. The earlier donor proposal below is background only. No new arm,
post hoc slice, exclusion, endpoint, decision rule or sample-size change enters this stage.

**Earlier live proposal.** On fresh paired starts, compare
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

For C, the [digits Q2 development freeze](../proposals/paperc_icml_outline_20261213/README.md)
stopped when the fitted rule kept all 15 late candidates. No new late digits block follows.
Apply the [Paper C distinctions](../../../canon/PAPER_C_PLAN.md#3-theory-and-the-experimental-test)
between a single intervention, deployment and learning methods to the new §4E studies.

For B, D.3c uses A0, A2, A3 and A5 on CIFAR-10, FashionMNIST and Breakout MinAtar. The eight-campaign
FashionMNIST engineering check passed (R1-D3C-SMOKE-RESULT). Retain the separate production note,
device checks, W=20, verification seeds, sidecar hashes and charge logs. Run the descriptive T1 comparison under
the [D.3c recovery order](#b-d3c-recovery) after its own production checks. Keep SGD-DL out of this roster.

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

### E. DACBench controls and transfer

**Scope and inputs.** R1-BC-DACBENCH adopts four tasks. The [study](../references/DACBench_study.md)
and [reference calculations](../references/dacbench_oracles.py) document the development cases.
From the repository root run `python3 docs/r1/references/dacbench_oracles.py`. Record the interpreter,
source hashes and output. This standard-library calculation reproduces mathematical fixtures only.
Check the adapter against [DACBench 90898823](https://github.com/automl/DACBench/tree/90898823d21afc7c3675b2488cfeb1f20df6e9c4).
Identify the offered-move screen, OneMax extension, quadratic variant and SGD-DL wrapper in every table.

**Before scoring.** Science freezes the development and independent evaluation grids, held-out instances,
legal observations, objectives, policies, tie rules, tolerances, weights, seed allocation and costs.
All examples below were inspected on 15 December. Use them for regression tests. Reserve new sizes,
action sets, function parameters and training roots for validation. Never select cells by observed gain.
Apply §6 and R1-BC-THREE-TIERS for new stages. Use the [batch protocol](BATCH_EXECUTION.md)
for eligible multi-root work. Keep B/C evaluation seeds disjoint and exclude existing protected data.
Keep a complete offer pair across prices, a full state/action table for each instance, or all branches
of one training root together. Exact calculations need numerical checks. Estimate uncertainty for
learned policies and sampled starts at the independent root or instance level.

**Deliverables.** Keep one manifest and report per stage under `docs/r1/reports/`.
Local supplies tests and reproducible commands. Compute records actual usage and paired coverage.
For each unit record the frozen prediction, chosen action, signed gain and any missing outcomes.
Attach exact action values and optimal sets only where available. Label estimated fork values explicitly. Preserve the full accounting even when there are no switches.
Writer links the reviewed records in the existing evidence tables and marks adaptations explicitly.

#### Shared bit-string model

Use elitist randomized local search (RLS). Flip exactly $r$ distinct positions uniformly without
replacement and retain a candidate with score at least the incumbent's. Give both controllers the same
length $n$, score $i$, legal radii $A$ and remaining mutation count $h$. Keep the suffix, future
randomness and optimal labels hidden. Count initialization separately. For a fixed cap, score the final
incumbent, absorbing at $n$. Keep uncapped solving time and native training rewards in separate columns.

- **LeadingOnes.** Count leading ones. With a uniform hidden suffix, improvement has probability
  $p_i(r)=\binom{n-i-1}{r-1}/\binom nr$. Conditional on success, the jump has probability $2^{-k}$
  at $1\le k<n-i$ and remaining mass $2^{1-(n-i)}$ at $k=n-i$. Otherwise stay at $i$.
  Convert discrete action indices to radii. Maximize over the permitted radii, including ties.
- **OneMax.** Count all ones. If $m$ zeros flip, the retained score is $i+(2m-r)_+$, with
  probability $\binom{n-i}{m}\binom{i}{r-m}/\binom nr$ for that $m$. Sum masses for identical scores.
- **Acceptance.** Independently enumerate all length-six strings and flip subsets for every legal radius.
  Require normalized, nonnegative kernels, agreement with enumeration and an absorbing terminal state.
  Check the adapter's action mapping, budget and uniform initialization by score. A mismatch blocks the
  affected result until resolved. Share the verified kernel version across B and C.

#### Paper B · LeadingOnes offers and execution price

The proposer draws $r$ independently from a known distribution. The controller can execute or skip.
Both arms know the score, price and proposal law. Hide the realized $r$ only in the context arm.
Do not expose a realized flip mask or a sampled candidate to either controller before the choice.
After execution reveal the exact candidate score and retain improvements. A skip pays zero. Use fresh,
independent suffixes across one-step trials and identical offers and potential outcomes within pairs.

1. For $i<n$, the expected retained increment is $u_r=2(1-2^{-(n-i)})p_i(r)$. Use the same rule in
   both arms, executing iff the forecast exceeds price $g$. Skip ties. The exact advantage of seeing
   $r$ is $D(g)=E[(u_r-g)_+]-(E[u_r]-g)_+$. Both arms face the same price in raw fitness units.
2. At $n=50,i=4$, offer 1 or 8 with equal probability. Gross gains are about 0.04000 and 0.16905.
   At $g=0.02$ both execute, at $0.10$ only the informed arm screens out radius 1, and at $0.20$
   both skip. Require $D$ of 0, approximately 0.030 and 0 respectively. Include boundary ties.
3. On held-out instances score exact forecasts first, then matched learned predictors with and without
   $r$. Reuse frozen predictions across prices. For each price report prediction error against realized
   retained increment, execution rate, switches in both directions, costs and paired net benefit per
   offer including agreements. For offer $j$, record $(a_{r,j}-a_{c,j})(\Delta_j-g)$ with execute
   coded 1 and $\Delta_j$ the retained gain under execution. Include uncertainty and the gap to the
   exact rule. Generate both potential rewards for scoring even if neither controller executes.
   Report a failed prediction even when the exact anchor passes. Noise and reinvestment change the
   question. Use §4C for noisy retention and §4A–B for live information and cap effects.

#### Paper C · Matched horizons

Match $n,A,h$, the initial bit-string law and information across the two tasks. Change only the score
function. Compute $V_0(i)=i$, $Q_h^*(i,r)=\sum_j P(j\mid i,r)V_{h-1}(j)$ and
$V_h(i)=\max_{r\in A} Q_h^*(i,r)$. Compare the maximizers at $h=1$ and at the actual horizon.
A strict reversal requires disjoint maximizer sets. The regret of choosing $r$ is $V_h(i)-Q_h^*(i,r)$.
Keep the value of one action followed by optimal play separate from the return of a deployed policy.

- Reproduce the full-radius $n=10,i=4,h=2$ OneMax check. Greedy chooses 10, planning chooses 8,
  with terminal values $32/5$ and $488/75$ and a gap of $8/75$. Check the matched LeadingOnes control.
  For $n=20,A=\{1,\ldots,20\},h=10$ expect strict conflicts at scores 8–11 only on OneMax.
- Retain the low-opportunity control $n=50,A=\{1,2,4,8,16\}$ at $h=2,3,5,10,20,40$. Neither task
  has a strict conflict there. Keep zero-opportunity cells and all ties in the denominators.
- On both tasks evaluate a development-tuned static radius, exact and learned one-step choices,
  a frozen lookahead policy and the dynamic-programming ceiling. Report the full map by score and
  budget, natural visitation, frequency-weighted regret, and terminal gains from paired starts.
  Report forced-state checks separately. A rare reversal can have little deployment value.

#### Paper C · Modified ToySGD

Use the verified scalar quadratic $f(x)=x^2/2$, $x_0=1$, $v_0=0$ and the true initial gradient.
Update $v_{t+1}=\beta v_t+\alpha_t x_t$, $x_{t+1}=x_t-v_{t+1}$. Fix momentum within an instance.
Use a finite learning-rate set, raw terminal loss and exhaustive action sequences. Check the first
update by hand. The archived study explains the default polynomial, zero-gradient reset and log-action
conventions. Document all changes from the upstream environment.

For two steps and $\alpha\in\{0.25,0.75\}$, verify all four sequences against
$x_2=(1-\alpha_1)(1-\alpha_2)-\beta\alpha_1$. The immediate choice is 0.75. The optimal first rate is
0.75 below $\beta=3/8$, either rate at equality, and 0.25 above it for $\beta\in[0,1]$.
At $\beta=0.6$ starting at 0.75 gives best terminal loss 0.034453125. Starting at 0.25 gives 0.000703125.
Check both sides and the tie. For held-out curvatures, rate grids, momentum and horizons, recompute
the reference using the specified derivative. Freeze switch predictions before comparing to it.
Report reversal error, terminal regret and the best tuned static schedule. A change in initial scale
alone gives little evidence of transfer. The numerical boundary belongs to the two-step fixture.

#### Paper C · SGD-DL transfer and application checks

Begin with the [bounded restoration and development pilot](#c-sgd-dl-pilot).

1. Pin dataset splits, architecture, optimizer and update convention, legal rates, checkpoint selection,
   remaining epochs, immediate comparator and one common continuation. Name validation loss as the
   selection metric. Reserve independent final evaluation data. Do not feed test losses to a controller.
   Explicitly select a momentum-SGD implementation for a momentum comparison. If using AdamW,
   identify its first-moment coefficient separately. Neither optimizer inherits the toy cutoff.
2. Save model and optimizer buffers, scheduler, sampler, batch order, augmentation, RNG and precision
   state. Restore identical actions twice on development checkpoints and verify trajectories within
   declared tolerances. Resolve failed restoration before evaluating that comparison. Pilot timing and
   memory, then size by independent training roots, paired variance, switch prevalence and attrition.
3. Fit matched predictors of next-epoch and terminal validation loss on development roots with
   identical pre-action features and capacity. Each chooses its lowest predicted loss with a frozen
   tie rule. Include a tuned constant rate. Lock recommendations before outcomes.
   From each eligible checkpoint fork every allowed first rate
   for one epoch with matched future data order, then follow the frozen continuation to the same budget.
   Score terminal validation loss under the immediate choice minus loss under the lookahead choice.
   Positive favors lookahead. Include zero for agreements. Report switches, signed losses, coverage, failed pairs,
   root-level intervals and compute. Count all branches and repeats in the cost. Estimate $Q_h^\pi$
   for these candidates. Selection of the best observed branch on the same outcomes is optimistic.
4. Writer separates exact state tables, learned validation, SGD-DL forks and existing autoresearch
   audits. Report case IDs, grid or root counts, input hashes, policy versions, costs, predictions,
   observed payoffs and uncertainty or exact arithmetic for each. Keep null and adverse comparisons.
   A successful fork test supports a local Q2 claim. Q1 still requires fresh whole-policy deployment.
   Retain Q3's separate RL comparison and the digits STOP. Do not pool across objectives or units.

### F. Generalization and outer model selection

**P0 · Establish independence.** Start with the [P3 assignments](../reports/p3_split_20261121/P3_SPLIT_20261121.md),
[frozen arms at 3177f02](https://github.com/dowlingwong/Agent_paper_B/blob/3177f02d7b7b8f071c83d3b627f6720d5329b06e/docs/r1/arms_frozen/C3_ARMS_FROZEN_20261208.md),
[development selection](../reports/p4_phase2_learning_readout_20261207/README.md)
and [decision replay](../reports/kev_decision_value_20261207/REPORT.md). Inventory released summaries
and permitted development metadata only. Distinguish an available model from a scored transfer test.
The 371-edit selection score, prior replay, registered tests and D.3 results cannot serve as new tests.

1. Local produces a root manifest with task and underlying dataset, split seed, training seed,
   start configuration, parent training run, checkpoint and optimizer hashes, stage, pre-action
   performance, proposer and audit seed namespaces, sweep, memory mode, descendants and fold.
   Group linked roots before splitting. Keep sibling checkpoints, both sweeps, revisions and forks
   together. Count missing roots, duplicates and overlaps. A different proposer or audit seed cannot
   create an independent starting model. Keep the original P3 assignment intact.
2. Record each candidate's source groups for SFT, normalization, early stopping, calibration,
   threshold fitting and all earlier selection. Include pooled data and alternate dataset names.
   Require zero held-out lineage overlap for each claimed split. If provenance fails, refit from
   a clean base or mark the cell unsupported. No substitution from a protected partition.

**Three planned comparisons.** Apply the split to every learned component and baseline.
Separate the train/validation/test assignment of optimization instances from each instance's
underlying model data. Keep final audit observations unavailable to selectors and controllers.

| Level | Construction | Check and interpretation |
|---|---|---|
| L1 | Hold out independent runs within each task. Balance stages where possible. Vary initialization and data split separately in new designs. | T0's joint seed changes both. Report a joint effect there. Use independent audit seeds for measurement. |
| L2 | Define early, middle and late by a task-specific schedule fixed on development runs. Compare all stages → new runs, early + middle → late, middle + late → early, early + late → middle. | Exclude the target stage from tuning in the three shift tests. Match training counts and compare on the same target roots with a mixed-stage control. Distinguish extrapolation and interpolation. |
| L3 | Inventory the seven T0 leave-one-node-out (LONO) fits. For each new transfer test withhold the target throughout fitting and selection. Group shared datasets when claiming dataset transfer. | Zero-shot uses source priors, scales and thresholds. For few-shot, allocate the same disjoint target calibration roots and costs to each arm. Report each task. Keep the stopped suite analysis closed. |

Use the existing T0 population for L1 and the L3 inventory. Follow the [DACBench v1.1 design](https://github.com/dowlingwong/Agent_paper_B/blob/6b45c51aef38045c02016ab9d5e2d19ed6b2f9c5/docs/r1/proposals/DACBENCH_DEFINITIONS_20261215.md)
for the prediction freeze and the original SGD-DL forks. Both prefix rates stop at epoch five.
They provide L1 variation within a stage. Preserve the v1.1 comparisons, scoring rules and seeds.

**Separate SGD-DL L2 block.** On disjoint training runs assign one early, middle or late checkpoint
per root before observing losses. Balance prefix rates across stages. Keep the same action set,
continuation and five-epoch horizon including the intervention. Record start and endpoint epochs
and recheck restoration at each stage. Price the longer prefixes separately. If a common horizon
is infeasible, report a joint change of stage and horizon and withhold a stage-only claim.
Measure initial quality with a separate pre-decision evaluation. Freeze quality cutoffs on source
runs and audit the start again independently. Never form groups from realized improvement. For P2
autoresearch, vary the initial configuration or use prefixes generated by a common frozen policy on
independent runs. Match prefix cost and remaining caps. Record the initial state actually restored.

For §4E reserve independent random starts and unseen lengths, score regions or horizons for the
bit-string tests. Identical sufficient states with different bit strings test sampling variation.
On modified ToySGD hold out dynamical parameters such as momentum or curvature and recompute the
reference. Changing only scale can leave the policy unchanged. Separate exact tables from model
transfer. A cross-task comparison requires compatible inputs, actions and a prespecified mapping.
Label every unsupported cell. Never imply that a synthetic predictor was Kev.

**P0 · Rank candidates on development data.** For T0 use only permitted train and dev roots,
nominally six plus three per task. Create three grouped folds within each task. Each root supplies
validation predictions once, with six other roots for fitting when complete. Publish actual counts
if lineage constraints or missing roots reduce support. Never split by edit. Refit each fold from
the same base or prove the existing fit used only its training groups. Fit any calibration inside
those groups. Reserve the validation fold for scoring. Keep this ranking exercise exploratory.

Use a fixed Kev size, base, data recipe and training budget. Prelist candidate settings such as
learning rate and training step, with the same training seeds for each. Aggregate seed replicates
within setting. Use the same candidate predictions for both selectors. Freeze tie rules, the
scoring population, execution price, verification access and decision rule before comparing ranks.
Choose one setting across source tasks per selector. For each held-out task or stage repeat the
entire selection on the remaining groups. As in [Franceschi et al.](https://proceedings.mlr.press/v80/franceschi18a.html),
the outer score depends on the fitted inner model. Here search is discrete. Use independent tests
to address [selection bias](https://www.jmlr.org/papers/v11/cawley10a.html).

| Selector | Outer objective on independent development predictions | Required evidence |
|---|---|---|
| Kev-Pred | Minimize mean RPS for the audited increment. | Report skill over the training prior and the history-only model. |
| Kev-Decision | Maximize mean retained increment less price times charged evaluations. | Use §4A common support, including agreements. Show execution and retention changes and signed costs. |
| Kev-Return · P2 | Maximize mean independently audited final-minus-start gain on paired development campaigns. | Give every candidate the same rollout and tuning allowance. Charge the additional runs. Reserve fresh roots for the final comparison. |

Support for one-step utility requires observed or independently measured outcomes for every action
needed in the comparison. A skipped, unmeasured run has unknown gain. Report coverage against the
eligible set. Use the common supported subset for the two rankings and give the wider RPS separately.
Average decisions within root, then roots within task, then tasks equally using frozen task scales.
Report per-fold and overall ranks, Spearman correlation of higher-is-better scores where defined,
winner stability, switch directions and signed value. Resample paired roots within task for intervals
conditional on the fits. Do not treat edits, folds or training seeds as independent tasks.

**P1 · Test the selected policies.** Follow the [independent deployment order](#b-4f-deployment).
Specify the minimum actionable disagreement and precision
from development prevalence, paired variance, attrition and cost before spending on deployment.
If identical or unsupported, document the reason and skip the redundant contrast. Otherwise refit
the selected settings by the same frozen procedure on eligible source data and lock both policies.
On new matched T0 starts compare Kev-Decision minus Kev-Pred as primary, with fitted LADDER and
history-only as references. Match start, proposer, information allowed by each arm, legal actions,
at most 20 charged worker runs and 80 manager calls. Audit final versus start on ten independent
paired seeds. Preserve failures, report actual calls, runs, training and sidecar costs, and show
the paired terminal effect with its interval. Lock sample size, multiplicity and missingness before
launch. Keep this new family separate from D.3 and §4A. A changed selector tests model choice.
Only the matched information intervention addresses what the edit itself contributed.

**Handoff.** For each authorized stage under [the reports directory](../reports/), deliver the manifest and overlap
check, candidate hashes and fold scores, selection record, locked policies, paired outcomes and
costs as applicable. Include a table by level and selector with RPS, priced utility and terminal
gain, their comparators, denominators, intervals and missing cells. Selection scores stay in the
development table. Use independent estimates for generalization claims.

### G. Learning when to look ahead

**1 · Define the decision.** Use [C's sufficiency test](../../../canon/PAPER_C_PLAN.md#when-one-step-control-suffices).
In exact controls verify that the expected sum of optimal action gaps along the one-step policy's
visits equals its terminal shortfall. Check ties and zero-gap states. Report both the frequency of
positive gaps and their share of total regret by stage. Keep the exact best action separate from
the feasible alternative below. A large worst-action loss can coexist with zero avoidable regret.
Compare with [Lazy-MDPs](https://www.ifaamas.org/Proceedings/aamas2022/pdfs/p669.pdf) in related
work. Its default policy and intervention penalty motivate a simple baseline. Here the question
is whether the gain from extending the decision horizon transfers to unseen starts.

**Development check for the continuation.** Reuse §4E with OneMax, 20 bits, all radii 1–20,
ten moves, a uniformly random bit string and the smallest radius on ties. Treat 20 as absorbing.
From the [solver](../references/dacbench_oracles.py) take greedy $b$ from the one-move table and
optimal $a_h^*$ from the table with $h$ moves left. Let $P_a V$ denote one transition under $a$
followed by value $V$. Starting with $B_0(i)=V_0(i)=i$, iterate $B_h=P_b B_{h-1}$ and
$V_h=P_{a_h^*}V_{h-1}$. Average over $i$ with weights $\binom{20}{i}/2^{20}$.

| Quantity | Reproduction target in fitness units |
|---|---:|
| Greedy throughout, $E[B_{10}]$ | 15.23894151 |
| Optimal first action then greedy, $E[P_{a_{10}^*}B_9]$ | 15.25976138 |
| Optimal throughout, $E[V_{10}]$ | 15.27729701 |

Divide both contrasts below by $E[V_{10}-B_{10}]$. The first gap $E[V_{10}-P_b V_9]$
accounts for **96.73%** of total regret. The actual gain $E[P_{a_{10}^*}B_9-B_{10}]$ from a
single intervention recovers **54.28%**. At score eight the two differences are +0.00072130
and −0.00063249. Check both signs and the matched LeadingOnes zero gap. Leave fractions
undefined for zero denominators. These are inspected arithmetic fixtures without inference cost.
Reserve new cases for evaluation.

**2 · Build supervision for Q2.** Freeze a budget-aware one-step policy $b$, a feasible lookahead
policy $\ell$, a common continuation $\pi$, decision-time features and root sampling probabilities.
Use one action type per test. For SGD-DL use the learning rates and restore checks of §4E. For
autoresearch distinguish E1 execution from E2 retention. Preserve the late digits STOP.
On training roots fit or cross-fit recommendations without the scored root. Lock both choices before
measuring outcomes. Restore both actions under matched future randomness, remaining caps and
continuation. With higher-is-better outcome $Y$ (negative loss for SGD-DL), use

$$Z_t=Y_t(\ell(x_t),\pi)-Y_t(b(x_t),\pi).$$

Average paired repeats within a decision. Keep agreements at zero before invocation costs, negative
effects signed, and missing measurements explicit. Apply the specified scientific failure score
where defined, including SGD-DL divergence. Infrastructure and restore failures follow the stage
STOP rules. Include randomly sampled low-score cases and record inclusion probabilities for
weighting. A single observed trajectory cannot supply this
label. Exclude future edits, branch outcomes, later checkpoints and evaluation data from features.

**3 · Predict before spending.** Start with a simple rule and a tabular regressor. Once development
coverage and precision support learning, train Kev by supervised regression on signed paired gains.
Use the same pre-invocation history, immediate forecast, uncertainty, stage and remaining budgets.
Exclude the lookahead recommendation itself if obtaining it costs a call. Compare a matched
immediate-only predictor. Select the threshold on development roots and freeze it for L1–L3.
With a fixed price invoke lookahead when predicted gain exceeds incremental cost in the same units.
With hard limits use an online threshold and remaining allowance, charging both prediction and
planning. Account for budget consumed by an invocation in the deployed transition. Avoid counting
the same cost twice. Offline top-k rankings cannot use future steps to trigger an online action.

**4 · Q2 prediction test.** On independent forks record root, step, split, remaining allowance,
policy hashes, pre-call score and intervention flag before outcomes. Then append both actions,
paired outcomes, charged cost and missingness. Report the mean signed gain of triggered decisions
over all eligible opportunities by held-out level, including zeros for abstentions and the sample
weights. Keep failed forks distinct from abstentions. Show missed gains, harmful switches, gain
versus invocation rate and root-level intervals. Use exact regret capture on oracle tasks only.
For noisy branches report independent signed payoffs by predicted score band. Never use the largest
observed branch return as ground truth. Report inadequate coverage or precision as a limitation.

**5 · Q1 online timing.** Use trajectories with multiple eligible steps and an allowance smaller
than the number of potential calls. The single-checkpoint forks above test a local intervention
only. Before each decision log remaining budget and the reason for invoking or declining lookahead.
Do not grant one trigger access to future opportunities to match realized calls retrospectively.
Deploy the frozen trigger from fresh paired starts against one-step only, random and simple
stage or uncertainty triggers at matched allowance, and always-lookahead where feasible under the
same caps. At a one-call allowance include the first eligible decision as a fixed trigger. Keep the
same lookahead routine for all triggers. Report audited gain, intervention count, computation and
failures, including state shifts.
Select the simple trigger on development data and lock it before testing. Compare Kev with that
trigger to measure learned timing and with one-step control to measure total policy benefit.
Keep the existing Q1 primary contrast. Report both differences even if they disagree. For example,
beating one-step control alone leaves open whether a fixed first call would work as well.
Any claim of retaining full lookahead performance requires a prespecified equivalence or
noninferiority margin. Keep Q3 conditional on the
existing RL go/no-go and compare with planning, imitation and contextual-bandit training under
matched information, data and cost. Preserve B/C seed exclusions throughout.

### H. Four experiments on model choice and teaching

**R1-BC-MODEL-STUDIES.** M1 reuses cleared data. M2 depends on its teaching signal. M3 needs a
valid generation interface. M4 depends on C's fork design. Those are different dependencies.
Keep the existing Gemma proposer, direct Kev SFT, frozen A5/A6 eligibility, gate and D.3 results
unchanged. No teacher answer substitutes for an audited label. Never send project rows to a
hosted demo. Record the exact local model revision, adapter, precision, inference mode, prompts,
candidate order, tokenizer limits and hardware. Cost the weights, runtime memory and prefill or
generation on the actual device before scaling.

| First panel | Role | What it tests |
|---|---|---|
| [D3-Mini](https://huggingface.co/vllm-sr/d3-mini) | Structured choices | A decision model near Kev-4B's size. Different training and backbones limit scale attribution. |
| [D3-Ultra](https://huggingface.co/vllm-sr/d3-ultra) | Structured choices and potential teacher | Whether a larger decision model can extract useful edit information. |
| [GLiDE-27B](https://huggingface.co/fastino/GLiDE-27B) | Structured choices and potential teacher | An alternative model already distilled from reasoning teachers. |
| [Nemotron 3.5 Lightning](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16) | Generative reasoning model and M3 proposer | Compare a common outcome forecast, then independently test code generation. |

#### M1. Forecasts and decisions on common edits

1. **Local, tier 2.** Check adapters first on known fixtures. Require the same 12 categories as
   the existing arms, one inert class and 11 intervals of standardized gain. Map by category ID.
   Read the complete option distribution from each structured model. For Lightning use a fixed
   constrained readout, for example normalized logits over 12 verified single-token identifiers
   with one common prefix. Record how reasoning mode affects this readout. An incompatible interface
   is a coverage result. Never silently coerce invalid JSON, pad missing bins or truncate an edit.
   Check normalization, boundary cases and stability to option order.
2. **Compute, tier 1 screening.** Start on the permitted Sweep 2 development roster from the
   [Qwen4 comparison](../reports/QWEN4_KEV_THREE_EXPERIMENTS_SUMMARY_20261207.md). Recover the
   eligible manifest from §4F first. The historical 181 edits span 21 starts, with selection overlap
   and only 124 valid Qwen4 forecasts. Include all eligible rows for the new models. Report valid
   counts by task, failure reasons, common-support scores and full-roster performance under one
   predefined fallback. Keep the 371-edit selection result separate. If the roster is inaccessible,
   report the missing coverage and use cleared grouped development folds only.
3. **Compare like with like.** Include task train mean, rule-adjusted prior, LightGBM, base Kev-4B,
   directly supervised Kev-4B and the four new models. Keep unadapted, source-calibrated and
   supervised rows separate. Fit temperatures and thresholds within source groups. Give each
   text model the same decision-time history with and without the proposed edit. Remove derived
   edit clues in the latter. Retain the same downstream rules and separately report rule overrides.
   A task prior needs no synthetic edit ablation. Use §4A for aligned versus shuffled checks.
4. **Return one paired table.** Report RPS as the forecast metric, Brier score and calibration
   by probability band, execution and keep switches, signed priced utility on supported decisions,
   actual calls, latency, throughput and device-hours. Pair by root, retain agreements and aggregate
   by task as in §4F. Show the common comparison against directly trained Kev and the within-model
   contribution of the edit. Treat a roster used to pick a teacher as development only.
5. **Science decision.** Identify useful complementary predictions or utility after calibration,
   their stability across roots and the cost of obtaining them. Set eligibility, uncertainty and
   selection rules before ranking. A better RPS alone permits a prediction study only. If action
   effects are absent, do not advance a policy claim. If no credible teacher signal survives,
   retain direct SFT and report why. Independent evidence requires a separate untouched population,
   a tier 3 comparison and a frozen readout. Preserve failures and negative results.

#### M2. Does teacher quality transfer to Kev?

Local fits identical Kev-0.8B students from the same initialization per seed. Use the same measured
rows, example order, updates, optimizer and tuning allowance. Use at least the direct control and
each qualified teacher separately. Compare the measured-label loss at $\lambda=0$ with

$$
(1-\lambda)L_{\rm measured}+\lambda\,{\rm KL}(p_{\rm teacher}\Vert p_{\rm student}).
$$

Use only teacher outputs for training groups. If teachers lack coverage, retain a direct control
on the identical subset and report the full-data control separately. Use §4F grouped source folds
to select the weight under Kev-Pred and Kev-Decision with the same candidate budget. Compare
students on disjoint starts, reporting RPS, utility, seed variation, teacher cost and any rank
reversal. Hold measured-label counts fixed. A claim about terminal returns requires fresh paired
deployment. A mixture of teachers is a later study only if individual teachers add different signal.

#### M3. Does Kev transfer between proposers?

Compute first checks Gemma 4 31B-it and Lightning on paired development starts. Match feasible
edit space, context, parser, retry rules, worker charges and manager-call limits. Count parse
failures, duplicates, semantic changes, supported audited edits and cost per usable row. Separate
interface defects from proposer quality. An incompatible node or an uninformative pilot stops
that extension. Never reopen the original cross-proposer test.

If feasible, use new root groups shared across proposers **within** a split, disjoint **across**
splits. Fit Gemma-only, Lightning-only and balanced mixed-source students with equal total
training rows. Evaluate each against both target proposers, yielding six cells. Keep the target
edits fixed when comparing students within a column. Report the same-source versus transferred
gap, mixed-source gain, support and costs by target. Comparing the two proposers' own terminal
performance changes the search system and needs its own paired contrast. Preserve all original
results. A small pilot does not authorize full sweep 3.

#### M4. Can teachers save measured continuations?

Science defines a transferable target under §4G. On development roots, use the four adapters
to predict whether switching to the specified lookahead action improves terminal payoff under
the named continuation. Use a common signed scale or prespecified bins and report calibration.
Preserve the pre-call information cutoff, including the cost of obtaining a recommendation.
Evaluate exact cases under the matching continuation. For SGD-DL or autoresearch, measure the
paired outcomes independently. Retain adverse switches and abstentions. Never rank teachers on
the same forks used for the final estimate.

Local trains direct and teacher-assisted Kev using nested subsets of the same training roots.
Account for all measured pairs used to choose or calibrate teachers and all additional unlabeled
inputs. Compare signed utility versus measured pairs and cost at a fixed invocation allowance.
Report the smallest tested count meeting a prespecified utility target with uncertainty, or
report that the target was not demonstrated. Use fresh Q2 forks for prediction value, then
fresh Q1 campaigns for learned timing against first-step, random and simple triggers. Leave
Super and Q3 conditional, with separate costs and no late-digits collection.

**Deliver once per study.** Link the manifest, prediction and policy hashes, paired table,
coverage, costs, intended use and decision in the existing card or stage record. For tier 3
include the explicit operation, locked estimator, precision, multiplicity and missingness rules,
then one verdict on released evidence. The Coordinator can batch a complete authorized block.
No new review per model, fold, training seed or root inside its locked scope.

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
their intervals and label uncertainty. Under **R1-BC-QUALITY-EXPANSION-DEC23 (E1 / `R1-C1-SEVERITY-READONLY`)**,
the author additionally authorizes one hash-pinned, read-only aggregate pass over the locked Sweep 1/2
audited tables (leaving `c1_rates.json` and registered intervals untouched) alongside the cleared 72-root
L1 development increments (`increments.jsonl` `ab772e7b…`) to replace `[0, 171]` with exact post hoc
descriptive counts, 10-seed audit-SE separation of clear drops from near-zero measurement noise,
edited-parameter-family × search-phase cross-tabs, and a 15–20-case development incumbent-poisoning replay.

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
fraction of observable gain recovered. Use ratios only on the mixture. In `decomposition.tex` and
reporting slides, state explicitly why the `m = j/192` grid, `|C_t| <= 6/192` channel bound and
52/68 non-reversing single-channel states place `G_full` at `0.00147344`, and display `Share of observable`
(`56.41%` recovered by the fitted rule, `43.59%` policy gap, alongside `84.66%` hidden-information loss)
beside `Share of full`. A new approved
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
  same price and actions. No scoring until scope and tuning support are established. Once §4A
  completes its terminal audit on `deepthought2`, unpark `compute-68` (`phase_prior_analysis.py`)
  and pair its offline readout with the closed-loop zero-task-tuning `A2-PriorDecay` arm on all
  126 D.3 starts under **R1-BC-QUALITY-EXPANSION-DEC23 (E2)**.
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

Science delivers one linked stage record to the coordinator with the claim, comparator, estimate, action and seed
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

**R1-BC-STAGE-SCOPE (author, 16 Dec 2026).** One stage approval covers execution, scoring, the specified reads,
analysis, the full report and publication of public artifacts. [Rules and limits](../../../canon/SCIENTIFIC_AUTHORITY.md#what-a-stage-approval-covers).
Order of engineering effort: §4A first, then the other Paper B evidence. Auxiliary synthetic work, LeadingOnes
included, gets checks in proportion to its risk and does not delay §4A.

1. **Explore.** Execute a development-only diagnostic directly. Put command, finding and next action on the card. Label it exploratory.
2. **Engineer.** Implement and run affected tests. Deliver a technical receipt. Run the full matched suite on the final code candidate only, except for a defined regression risk. No repeat review of unchanged work.
3. **Evidence.** [Science](../../../canon/SCIENTIFIC_AUTHORITY.md) combines preregistration, prediction lock, analysis, launch bounds and the exact operation in one version. Assess the frozen version once, resolve affected blockers only, then execute and collect automatically within those bounds. Run mandatory machine checks at the point of use. Keep protected reads separate from automatic retries. Interpret the released result once. Writer cites that verdict directly.

Use one record with links per stage. Preserve original attempts and signed pins. Include
[one conditional CPU admission retry](BATCH_EXECUTION.md#cpu-admission-retry) in each new
eligible tier 3 stage. Resolve qualifying failures on the existing card without waiting for the
author. No blind relaunch, release, upgrade of exploratory material or waiver of reserved incidents.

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

These are handoff specifications. Record actual assignments and acceptance in the live queue. Keep
protected reads outside the batch system. The completed gate and C1 reads in §2 stay closed.

### Local branch limit

Use [R1-LOCAL-BRANCH-LIMIT](../../../canon/LOCAL_BRANCHES.md) for every card, reviewer and handoff.
The shared research repository has a maximum of 20 local branches. At acceptance the Coordinator
records and automatically archives released temporary names after verifying publication. Reconcile
on change. The local script checks counts while idle. Keep working detached even when every slot is occupied.

### Worktree allocation

Apply [R1-WORKTREE-LIMIT](../../../canon/WORKTREES.md) in the same inspection as the 20-branch
check. Count all registered paths. Reserve the final eight at 24 and stop allocation at 32.
Assign one owner per slot. Return verified slots after acceptance and reuse them before adding any.
The shared helper `tools/worktree_budget.py` handles admission. Polls need no checkout.
Mandatory fresh evidence directories and independent review isolation remain binding.

### Coordinator dispatch

Follow [event checks](../../../coordinator.md#event-checks) after explicit resumption. One Coordinator, one Science queue. A restart cannot extend an authorization.

1. Fetch and verify the current `COORDINATOR` holder. Reconcile this runbook with published `main`, signed PLAN,
   open cards and worker reports. Link completed work and retain the IDs of existing cards. Refer reserved matters to
   the author in `AUTHOR.md`. Route scientific decisions under §6.
2. For each unassigned deliverable, write one card under `tasks/<role>/` on `coord/coordinator`. Give it one owner,
   a runbook section or PLAN row, dependencies and their owners, base SHA, inputs, scope, review and acceptance
   checks, and the expected report. Issue a superseding card when an active card changes.
3. In `STATE.md`, keep one ordered queue each for Compute, Local and Writer. Record the current task, the next
   runnable items, and the owner and prerequisite for each blocked item. Link the relevant single Science decision. After each delivery, check which dependent cards can become ready and update the order.

### Parallel work

Use [R1-BC-CONTINUOUS-DISPATCH](../../../canon/SCIENTIFIC_AUTHORITY.md#continuous-dispatch) in
the existing dispatch loop. At a new wait, delivery, review response or change of capacity:

[R1-BC-EXPERIMENT-TIME](../../../canon/SCIENTIFIC_AUTHORITY.md#protect-experiment-time)
Check for an existing implementer and running tests before assigning a fix. On a second return
for the same cause, combine the remaining cases on that card. Continue independent work.

1. Dispatch each eligible approved operation now. Keep the first-pair technical stop and all
   required holds. Route nonblocking maintenance to a separate card without changing launch pins.
2. Check both desk queues. Reuse current cards and skip completed or duplicate work. When useful
   work exists, assign one ready deliverable per free role and order a next independent card for
   each busy role. A blocked card keeps its owner and clearing event. Move ready work ahead of it.
3. Publish changed cards and order together. From the original Mac checkout signal each newly
   ready role once with `python3 -B tools/paperbc_flow.py signal ROLE` (local, writer or compute).
   A signal only requests a fresh check. Retain the normal change check if notification fails.
   With no eligible item, wait quietly for a named dependency. Never create work to fill a slot.

Choose an unfinished deliverable from the work order. Check existing owners, active cards and
accepted reports before dispatch. Use separate files and cleared inputs. Only issued cards authorize
work. Reserve the resources committed to Paper B.

| Role | Examples when independent work is available | Done when |
|---|---|---|
| Local | After critical repairs, check an unverified §4C proof example or reproduce a released D.3 cost count. | Supply a reproducible check and any discrepancy without fitting, opening new data or changing the scoring rule. |
| Writer | For a newly released block, check the wording and figures against the Science verdict. Otherwise resolve an outstanding proof reference or review comment. | Link the affected text to the verdict or list the resolved references. Keep missing estimates open. No submission. |

### Worker cycle

1. Fetch the queue and your reports. Resume active work first, then take the first ready card in your role's queue.
   Use an assigned isolated detached slot and push to the remote task branch. If the work is running elsewhere, check the
   recorded job ID before submitting again.
2. Deliver the result or STOP through `coord/<role>`. Fetch the queue again immediately and take the next ready
   card. Continue independent cards while a dependency is blocked. Record the blocker and its owner.
3. When there is no runnable work, wait on a local change check. No recurring prompts, empty reports or idle pushes. Keep active monitors separate and signal on exceptions.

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
Remote Control and the local event watcher. Do not recreate an in-session cron. [Claude Code Remote Control](https://code.claude.com/docs/en/remote-control)

## 8. Development follow-ups

These secondary projects follow the core evidence work. Retain the prior paired attempts and
report each as development only. The Gemma interface retry remains behind the D.3c smoke and
the existing restart decision. Keep other agents and GPU services isolated.

### Development follow-up on the three experiments

**Reference models.** Keep Gemma 4 31B-it Q4_K_M as proposer and use measured labels for direct Kev
SFT in the existing studies. Use §4H for the separate model comparisons. Record Qwen4 forecasting,
Qwen4-to-Kev distillation and the CIFAR-10 proposer comparison as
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

Science can propose three development arms on paired instances. Compare one serial proposer, independent
parallel proposers, and a parallel team with specialist roles and a shared ledger. Match total LLM calls,
tokens, charged worker runs and verification access, including aggregation overhead. Report paired
independent audit gain, candidate overlap, and elapsed time. The last contrast estimates the joint change
from roles and sharing. A separate comparison is needed to attribute their effects individually.
