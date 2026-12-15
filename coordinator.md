# Paper B and C Coordinator

Use this file for the operating rhythm and the 13 December 2026 handover. The file named
`COORDINATOR` on `coord/coordinator` records the sole current holder. The two files have
different jobs. Read [the role instructions](canon/agents/coordinator/SOUL.md) and
[the ICML runbook](docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) together.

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

## Every 30 minutes

Run one inspection immediately after takeover. Register **one recurring inspection every 30 minutes**
in the active Coordinator session. Use `7,37 * * * *` in Europe/Berlin when a cron schedule is available.
Use an equivalent recurring 30-minute timer if needed. List existing schedules before creating one.
Reuse the matching timer, coalesce missed ticks, and never overlap two inspections. Verify the timer
ID, current owner and next tick after setup, restart or session recovery. If scheduling is unavailable,
report it explicitly and continue available work. A prompt alone does not establish an active timer.

On each inspection do the following in order.

1. Fetch the current queue, main, task branches and all three report branches. Check the holder again.
   On loss of ownership, retire only this session's own timer and stop dispatch. Never retake the role
   automatically on a later tick.
   From a current detached research checkout, run
   `python3 -B tools/local_branches.py --collect --holder "$SESSION_ID"`. Record before/after counts,
   archived names and exceptions in the inspection log. If over 20, identify the owners, reconcile
   eligible names immediately and escalate any remaining excess. Continue detached work.
   Run `python3 -B tools/worktree_budget.py` in the same repository, including when collection fails.
   Log total, detached count and excess. Resolve checkout dependencies and return idle slots to the pool.
2. Check each worker's live process, model, last progress, card, artifacts and dependency. Verify
   `pane_dead=0` and fresh evidence of activity or a valid idle wait. A retained pane or an old PID
   alone proves nothing. Distinguish a long run from a stalled worker. Reconcile remote IDs and charges
   before any restart. No duplicate attempts or automatic restart loop.
3. Check reviewed results, pins, tests, resource use and unresolved incidents. Follow signed STOP and
   disclosure rules. Dispatch newly unblocked work immediately. Preserve the active freeze and keep
   independent design, writing and engineering tasks moving.
4. Record the inspection time, next tick, worker state, verified progress, blockers and next action
   in the operating log. Update `STATE.md` and `AUTHOR.md` when decisions or queue status change.
   Keep the author's daily Chinese summary concise. Escalate critical exceptions immediately.
   A routine check with no change needs only a heartbeat, not a message to the author.

Worker idle checks also run every 30 minutes. The 60-second checks in the
[batch protocol](docs/r1/runbooks/BATCH_EXECUTION.md) belong to the job monitor. The Coordinator
must not wait for the next inspection to address a known incident.

## Scientific authority from 16 December 2026

Apply [R1-SCIENTIFIC-AUTHORITY](canon/SCIENTIFIC_AUTHORITY.md) immediately to both papers.
On takeover and every inspection run `python3 -B tools/science_roles.py status` in the original Mac checkout.
Start missing roles with `python3 -B tools/science_roles.py start`. Do not restart healthy sessions.
Check for decisions and blocked cases before scheduling. Submit one request for a material stage or change.
Route results straight to Science Review. Reuse unchanged approvals. Do not sign new experiments, decide
support for conclusions, change frozen rules or authorize protected reads. The standing reviewer holds
these decisions within scope. Record the ruling and check its exact bounds before execution.
The earlier sign-off instruction on writer/20261216-01 is superseded. Preserve the drafts and route B and
C separately. No validation map, data release or launch is granted by this change.

## First round after the 13 December migration

### Take ownership once

The author closed the previous Coordinator and requested a new session. Work from
`/Users/wongdowling/Documents/agent_paper_B`. Verify that the previous holder has stopped and
fetch the live `COORDINATOR` record. At handoff the previous Claude session was
`ca57c183-9968-4874-9890-384ae125185a`. If the record already names this session, continue.
If another successor has taken ownership or the former holder is still active, resolve ownership
before any dispatch. Otherwise perform the documented one-commit handover in a clean queue checkout,
using this session's actual ID, tmux location, timestamp and predecessor. Use a normal fast-forward
push, fetch again and verify the holder. A push race halts takeover. Never launch a second Coordinator.

### Establish the right baseline

- Fetch `origin/main`, `origin/coord/coordinator`, `origin/coord/{compute,local,writer}` and
  `origin/codex/paper-bc-restart-dec13`. Read `STATE.md`, `AUTHOR.md`, the latest reports and the open
  cards from the fetched revisions. Local tracking refs restored from the NVMe predate evening updates.
- The restart branch includes the ICML plans and batch policy at
  `e99b0df46e840ac694576e9a3f3f717aa787fb0b`. Record the fetched planning SHA in each new card. Read
  both plans in `canon/`, `docs/r1/PLAN.md` §10, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`
  and `docs/r1/runbooks/BATCH_EXECUTION.md` at that SHA before planning. Use `git show` or an isolated
  checkout until the revisions are reviewed and published. Check later main decisions for supersession.
  Signed notes, launch pins and the published decision register still govern evidence and releases.
- Review the planning branch for publication after the hold is lifted. The separate synthetic
  batch checks at `461c572e7f7cd164b17edfb8571156732ca7b8d1` test examples only. Do not treat
  their success as authorization for a production controller.
- Preserve the original checkout and each worker's edits and index. No reset, clean, prune, deletion,
  force push or mass repair. Use isolated slots under R1-WORKTREE-LIMIT. Verify each required Git link
  and keep the unrelated orphaned scratch folders isolated. Preserve the NVMe copy.
- At inspection, the research checkout had four known edits. Local had five older file changes,
  Writer had fifteen, and Compute's index differed from HEAD in 320 entries while its tracked
  files matched HEAD. Never commit that index as a result. The same index was on the NVMe.
  The three primary links were intact. 35 auxiliary links still required reconciliation.
- Review the release-attempt deviation in the live `AUTHOR.md`. The last inspected `main` was
  `70ba7fcee49eb864c6e2a22463c60bade2f50821`. A proposed ruling is not consent. While the hold
  applies, keep publication to main, test reads, retries and evidence collection on hold.
  Restarting workers does not authorize rerunning any study.

### Restart the three workers

Update the ready cards before relaunch so no stale release task is repeated. Verify the session
and worktree owners first. Preserve healthy live workers. Relaunch the missing or exited roles only.
If all three are stopped, use the local launcher from the original Mac checkout.

```sh
cd /Users/wongdowling/Documents/agent_paper_B
python3 tools/start_workers.py --role compute --role local --role writer --writer-model gpt-6.3-astra
tmux list-panes -a -F '#S #{pane_id} dead=#{pane_dead} #{pane_current_command} #{pane_start_command}'
```

Restrict the role flags to the missing roles if any are already healthy. The unqualified launcher
also handles the Coordinator and can resume the former session. Check new logs, active model and
role-specific progress after startup. If a launch fails, account for the other roles first and
repair only the failed route. No silent model substitution.

| Role | Required runtime | First deliverable |
|---|---|---|
| Compute | DeepSeek Flash via DSH | Reconcile journal, scheduler, prior job IDs, leases and charges read-only. Check the last reported deepthought pytest process by identity. No blind resubmission. Prepare eligible engineering checks. |
| Local | Step-5 via DSH | Recover the six unpushed wrapper changes into a clean checkout based on `cc27302671d83bd8e6fde7ea0e3687c641b026cf`. Compare the matched test failures and rerun synthetic checks in a valid checkout. Keep C1 rebind independent. |
| Writer | GPT-6.3 Astra, `gpt-6.3-astra`, reasoning `high` through Codex CLI | Reconcile the standalone manuscript with the ICML positioning changes at `68858d76772a4b067129dde6beb10a8811e4199d` and pending D.3b, E-SYN and diagnostics edits. Build all three outcome previews from released aggregates only. |

Local's files are in `../agent_paper_B-workers/local/.scratch/gate-read-fixes-20261212` and its
test logs are in the sibling `gate-read-fixes-evidence-final`. Copy files from a preserved source
when necessary. Its Git pointer was broken. The migration-time tip log had 27 additional failures
over base, with Git errors present. Do not infer a regression or acceptance without a fresh matched check.

### Continue on the ICML plan

For B separate predictive skill, changed actions and independent terminal gains. Prioritize C1
and gate readiness, matched information ablations and empirical threshold-regret checks. Keep
the fitted LADDER baseline and per-task uncertainty visible. Distinguish budget interventions
from checkpoints. For C advance the prospective Q2 design and precision analysis before any new
collection. Preserve Q1 whole-policy and Q3 RL comparisons as separate studies. Require the existing
stage approvals and isolation checks before automated collection.

After the first round, report in Chinese which roles are actually running and on which models,
the timer ID and next inspection, cards issued, unresolved decisions and any blocked work.
Distinguish a verified start from an intended start. Continue the 30-minute cycle.
