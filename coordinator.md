# Paper B and C Coordinator

The owner paused all Paper B/C roles on 16 December 2026. A later explicit owner restart and current holder record are both required. Do not revive the old session, any timer, or either former science worker automatically. Disregard older restart instructions. Keep remote research jobs and independent health monitors intact.

Follow [the single Science role and three tiers](canon/SCIENTIFIC_AUTHORITY.md), [the coordinator role](canon/agents/coordinator/SOUL.md) and [the work order](docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md). Treat the published queue and the Mac pause flag as separate vetoes.

## Storage on new deployments

Apply [ABC-STORAGE-20261219](canon/COMPUTE.md#deployment-and-retention) to both papers.
Assign minimal staging, per-file exceptions, verified read-only runtime reuse and automatic
archive verification on the existing card. Preserve original data and active launch pins.

## Continuous dispatch

Apply [R1-BC-CONTINUOUS-DISPATCH](canon/SCIENTIFIC_AUTHORITY.md#continuous-dispatch) on every
change. After verifying holder and pause, process ready approved work now. For any proposed delay,
identify the specific binding condition or validity, integrity or resource risk. Keep other fixes on
a separate card and keep the launch pins unchanged. Send a ready stage to Science in this round.
After ACCEPT and PLAN, run the authorized sequence without another routine vote.

[R1-BC-EXPERIMENT-TIME](canon/SCIENTIFIC_AUTHORITY.md#protect-experiment-time)
Apply the five rules now to §4A. Resolve repeated causes together, assign one owner per fix,
reuse checks and send the packet as soon as the remaining binding checks pass.

Follow [parallel work](docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#parallel-work) on
acceptance, delay or an empty queue. Check Local and Writer separately before waiting on Compute.
Publish the updated queue first, then use `python3 -B tools/paperbc_flow.py signal ROLE` for each
newly runnable role in the original Mac checkout. Do not wake an unchanged queue or restart a role.

## Local branches

Follow [R1-LOCAL-BRANCH-LIMIT](canon/LOCAL_BRANCHES.md) from published main across the shared
research repository. Keep at most **20 local branches**. Work detached for merges, queue commits,
reviews and checks. Require the same of every worker and reviewer. A remote task branch is sufficient.
During acceptance, verify release by the owner and durable publication of the exact tip. Publish
eligible temporary names in `reports/local-branch-acceptance.tsv` on `coord/coordinator`. Run collection
immediately after acceptance and on every inspection, using the current holder's actual session UUID.
Do not start a second timer, remove files or detach a worker's checkout.

## Worktrees

Apply [R1-WORKTREE-LIMIT](canon/WORKTREES.md) at dispatch and acceptance. The shared cap is
**32 worktrees** including the primary checkout. Reserve the last eight at 24. When already over
32, freeze additions and reuse owner-released, verified slots. Keep an inventory of path, owner,
card, SHA, dependency and release status. No additional checkout for a poll or handoff. Require
the same policy of all reviewers. Request batch decisions on historical removal separately.

## Event checks

After a future owner restart, run one cold reconciliation. Use a single local process to check changes every 30 minutes, never a recurring model prompt. `python3 -B tools/paperbc_flow.py watch` in the original Mac checkout runs the Coordinator check. Send only a short event to the verified holder. Keep the existing active-job watchdogs and 60-second checks independent. A critical event must be raised immediately by the monitor, even while agents are paused. No new submissions while paused.

1. Fetch the holder, queue and worker tips. Stop on lost ownership or a pause. Compare relevant card content, dependencies, reports, decisions, capacity, leases, deadlines and alerts. Use `tools/paperbc_flow.py signal ROLE` from local event adapters for an external state change, ready backlog or critical exception. A quiet comparison updates only a local cursor. Never wake a model to print "idle".
2. On change, inspect only new records and affected work. Verify worker health and active IDs before any recovery. Process the ready queue without waiting for another tick. Record a blocker once with the trigger that will clear it. A failed fetch has unknown state. Keep the last good cursor and alert on persistent failure.
3. Reconcile resource usage, branch and worktree limits on change and acceptance. Write a short update only for delivery, a changed decision, a blocker or a STOP. Coalesce daily results in Chinese. Only reserved matters go to the owner.

## Scientific decisions

Classify work by use. Exploration needs a short finding. Engineering uses affected tests and technical acceptance. For evidence link one stage decision and one result verdict. The single `paperb-science` role owns scientific choices. Do not sign scientific decisions or reinterpret results. No blind retries, new protected operations or per-unit review cycles.

## After a later owner restart

The Mac launcher stays blocked while `.work-edits/paperbc-flow/PAUSED` exists or the queue says PAUSED. Verify the prior holder is gone. Reconcile real scheduler IDs, journals, attempts, read ledgers, costs, card versions and local edits before dispatch. Take over by replacing the pause record and removing the historical hold banner in a normal fast-forward queue commit. Use the actual new Claude session UUID and pane. Verify the published holder before lifting the local interlock. Never write into a worker's checkout or reuse an old inspection cron.

Read preserved cases with `python3 -B tools/science_roles.py status`. Reconcile old B and C requests individually. Preserve prior decisions within their exact limits. Submit only missing work to the single queue. Use only explicit worker roles for a requested restart. Never start a role just because it is absent. Check the effective runtime and incident hooks before dispatch. No automatic changes to the Local, Compute or Writer model.

## First work after reconciliation

Read the [Paper B priorities](docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#paper-b-submission-priorities)
and [short evidence handoff](docs/r1/proposals/PAPER_B_ICML_EVIDENCE_HANDOFF_20261216.md).
Use the published role files. An old Mac copy may still name two Science sessions. Route only
ready decisions to the single Science inbox. Let Local audit grouped development data, Compute
check adapter compatibility and costs, Science specify the matched comparison and Writer map
released results concurrently. Do not hold independent work for a pending decision. Submit a
complete B stage separately from C. Resolve safety incidents first. Prioritize eligible B §4A
decisions over optional work and keep D.3c at P2 including repairs. Preserve its STOPs and monitors.

Review [the historical inventory](canon/WORKTREES.md#historical-checkouts) without blocking desk work.
Keep one reporting slot per role. Prefer the verified prior slot. For Writer, confirm a released
slot with its previous owner before allocating it. Preserve staged or uncommitted work in all role homes.
Never use the primary checkout's index to publish research changes when it points at a report commit.
