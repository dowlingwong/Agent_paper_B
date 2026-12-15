# canon/ — the short canonical documents

**Only what an agent or a new session must know to act correctly.** Reports, reviews, drafts and records stay under
`docs/`. Authority: `docs/r1/PLAN.md` §10 rows control wherever a file here differs (R1-CANON-FOLDER). The coordinator
updates these files in the same merge as any row that changes them.

| File | Content |
|---|---|
| `PAPER_B_PLAN.md` | Paper B: question, claims, design, state, order of steps, next actions by owner |
| `PAPER_C_PLAN.md` | Paper C: the same, shorter |
| [`WORKTREES.md`](WORKTREES.md) | 32 registered worktrees including the primary checkout, reserve from 24 and reuse after release |
| [`LOCAL_BRANCHES.md`](LOCAL_BRANCHES.md) | 20 local branches across all worktrees, detached delivery and automatic archival after acceptance |
| `COMPUTE.md` | hosts, accounts, file systems, CPU, GPU, memory, limits, known conditions |
| `agents/coordinator/SOUL.md` | the coordinator: watches, verifies, merges, hands out tasks |
| [`agents/design/SOUL.md`](agents/design/SOUL.md) | research questions, experimental contrasts, resource/cost design and runbook handoffs |
| `agents/writer/SOUL.md` | manuscript, figures, paper build and review responses |
| `agents/local_worker/SOUL.md` | the desk worker on the Mac |
| `agents/compute/SOUL.md` | the compute agent: every server; finds free resources and runs the work there |

The [documentation index](../docs/r1/README.md) locates experimental records and signed notes. The
[next-phase runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md) gives the work order.
Paper B LaTeX lives in [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) (R1-MANUSCRIPT-REPO). Writer delivery reports
on `coord/writer` name the manuscript repository, branch and commit.

## Who decides what

[R1-SCIENTIFIC-AUTHORITY](SCIENTIFIC_AUTHORITY.md) governs both papers, including open cards.
Design proposes. Independent Science Review evaluates the design and evidence within the approved scope.
The Coordinator executes approved work. A result verdict and the choice of a paper's headline claims are distinct.

| Level | Who | What | Where it is recorded |
|---|---|---|---|
| 0 | the agent doing the work | Everything inside its task that changes none of: which evidence is collected or how it is read; a cap or budget; a signed file; another agent's work; anything that cannot be undone. Examples: how the code is written, test design, review rounds until accepted, a retry after an infrastructure failure in a new attempt directory, waiting for a slot or a lease, CPU sets within the rows, read-only diagnostics, merging `main` into its branch | one line in its report ("decided alone: …") |
| 1 | Coordinator | Task order, resources, operational acceptance, authorized starts and retries, publication under existing checks | Queue and execution record |
| 1 | Design then independent Science Review | Designs, contrasts, stage decisions and within-scope changes to core or frozen experiments. Science Review directly assesses released results, support for conclusions and protected-operation requests | Existing task and review record, consequential decisions in PLAN §10 |
| 2 | Author | Direction, contribution, central hypotheses, headline claims, scope, cap increases, evidence-validity STOPs, credentials and deletion outside explicit grants | PLAN §10 |

When unsure of the level, take the higher one. Group related Level 2 choices in the stage decision, then bring
ready decisions together in the daily digest. Give the options, the recommendation and reason, the cost,
what each choice blocks, and the reply that approves it. Keep independent work moving while a decision is pending.

## Rules every agent keeps

1. **`main` is published by the coordinator only**: without asking for the classes R1-AUTONOMY (3) names, otherwise
   on the author's "推 main". No other role pushes `main`. No force push anywhere. Merges to `main`
   are merge commits (no squash, rebase or cherry-pick), so launch commits keep their hashes.
2. **Preserve all files and history.** A file to remove goes to `_to_delete/` for the author.
   R1-LOCAL-BRANCH-LIMIT authorizes only the Coordinator to archive accepted temporary local names.
   [All roles work detached](LOCAL_BRANCHES.md) and share a ceiling of **20 local branches**.
   [Count every checkout](WORKTREES.md) against the shared limit of **32 worktrees**. Reuse released
   slots first and use `tools/worktree_budget.py` for all new allocations.
3. **Credentials are never read:** `~/.config/r1/secrets.env`, key files, `~/.docker/config.json`, `.docker-config`.
   No `docker login`.
4. **Sealed data stays sealed.** Test labels and evaluation values are read only after their release row. A read by
   mistake is a STOP and is reported at once.
5. **Evidence runs start only from the launch commit a signed note names**, with the note's check passing. No
   assertion is relaxed, no request edited to get a slot, no run resumed into an old directory. Where a job runs is
   otherwise free (R1-HOST-FREE): only runs that are compared with each other stay on one hardware class.
   No wall-clock limit and no calendar date decides anything (R1-NO-TIMEOUT, R1-STEP-ORDER); a step starts when
   the steps it depends on are complete.
6. **A STOP is a result.** Stop that line, keep the scene, report it. Do not work around it.
7. **Every unit is reviewed by a fresh agent that did not write it**, until the review says "accepted"; code units
   also show the full `r1/tests` suite with zero new failures against their base.
8. **Other users' processes and files are never touched.** Shared hosts keep their limits (`COMPUTE.md`).
9. **Files are written in English. The author is addressed in Chinese, briefly.**

## Batch operations

The [batch protocol](../docs/r1/runbooks/BATCH_EXECUTION.md) is shared by all roles. Use it for
eligible, authorized multi-root work. Existing notes and one-time operations retain their original
controls. Check the [recovery sequence](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#recovery-before-dispatch)
after a checkout or shared Git directory moves.

## How work moves

The repository carries the messages (R1-AUTONOMY):

- **Tasks.** The coordinator breaks down the next-phase runbook into one card per deliverable on `coord/coordinator`
  under `tasks/<role>/<YYYYMMDD>-<nn>-<slug>.md`. Each card gives its source, inputs, dependencies, acceptance checks
  and report. `STATE.md` orders the queue for each role and records current work and blockers. `AUTHOR.md` records
  decisions that wait on the author. Follow the [dispatch procedure](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#7-dispatch-and-run-the-queues).
- **Science requests.** Use the [standing roles](SCIENTIFIC_AUTHORITY.md) for material decisions. Keep existing engineering review and execution routes.
- **Reports.** Each agent writes one file per finished task or STOP to its own branch (`coord/local`,
  `coord/compute`, `coord/writer`): `reports/<YYYYMMDD>-<nn>-<slug>.md` with the task id, the result in five
  lines, each branch and tip, each sha256 that matters, what it decided alone, and what it needs. A report may carry
  `for: <role>`; that role treats it as a task (a direct hand-off).
- **One writer per branch**, so pushes never collide. The `coord/*` branches hold messages only, never code.
- **One coordinator at a time.** The file `COORDINATOR` on `coord/coordinator` names the session that holds the role.
  Only that session writes tasks and publishes `main`. A hand-over is one commit to that file by the session taking
  over; a session that finds another name there stops coordinating.
- **Rhythm.** A worker fetches after each task and takes the next ready card in its queue. It checks for new work
  every 30 minutes while idle. The coordinator [inspects the queues every 30 minutes](../coordinator.md#every-30-minutes), verifies and merges
  what is ready, and writes the next tasks.
- **The author** gets one Chinese digest a day with completed work, results, next steps and decisions.
  Raise a Level 2 decision immediately if it blocks the critical path. Follow existing incident and resource
  reporting requirements.

## Roles and what runs them (R1-AGENT-RUNTIMES, R1-AGENT-COMPUTE)

| Role | Runs on | Where |
|---|---|---|
| coordinator | Claude Opus 5.5, soft limit only | a tmux session that stays up |
| writing and brainstorming | Codex GPT-6.3 Astra, high reasoning effort | `paperb-writer` in Codex CLI signed in with ChatGPT, working in a [paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) checkout |
| [Design](agents/design/SOUL.md) | GPT-6.3 Astra, extra high | `paperb-design` on the Mac |
| [Science Review](agents/science_review/SOUL.md) | GPT-6.3 Astra, extra high, independent context | `paperb-science-review` on the Mac |
| local worker | Codex GPT-6.3 Astra, medium reasoning effort (R1-LOCAL-RUNTIME-ASTRA; Step-5 before 13 Dec) | `paperb-local` in Codex CLI signed in with ChatGPT |
| compute agent | DeepSeek Flash through DeepSeek Harness (`dsh` headless), R1-COMPUTE-DSH | `paperb-compute`, with SSH to the hosts in R1-AGENT-COMPUTE |

A new session of any role starts by reading this file, its `SOUL.md`, `PAPER_B_PLAN.md`, `COMPUTE.md`, and the PLAN
§10 sections dated after the plan file's "as of" line.
