# Compute 20261213-90 — storage inventory before the /Volumes/mac_mini_backup migration (report only)

**for: coordinator**

## Stated before the work

- **Task ID.** `compute/20261213-90` (TOP PRIORITY, report only; migration executor is the
  coordinator only). Queue `origin/coord/coordinator` `ff1aed97` (13 Dec, 02:14 inspection);
  execution authority `origin/main` `66cd5088c6a48c4cbc97874e597ecd0d9f673671`; reports base
  `origin/coord/compute` `4ea0b695f` (report 274).
- **Deliverable branch.** `compute-20261213-90-storage-inventory`, based on
  `origin/coord/compute` `4ea0b695f`; the tip carries this report and its evidence. Work was done in
  a fresh clean worktree `/private/tmp/pb-compute-90`; the assigned worktree was not modified.
- **Next action stated before the work.** Take the inventory read-only: one row per path Compute
  owns or created, with size, registered-worktree state, branch/HEAD, Git-link health, uncommitted
  entries, local-only commits and a DONE/KEEP/ACTIVE disposition; then return to the queue and resume
  `compute/20261213-02`.

No other report for this task exists on `origin/coord/compute`, and no `compute-20261213-90` branch
exists on `origin`. This is the first delivery. Nothing was moved, deleted, pruned,
`git worktree remove`d or pushed except this report branch. No credential file was read.

## Result (five lines)

- **257 inventoried paths, about 54 GiB: 163 DONE, 91 KEEP, 3 ACTIVE.** The machine-readable table
  (one row per path, KiB, Git state, disposition and reason) is
  `reports/20261213-90-storage-inventory/evidence/inventory.tsv`, sha256
  `f4eae5ce412fc60ba84d38b022cfae0c41b734861a7eb998e63af332a3108919`.
- **Actor paths.** `/Users/wongdowling/Documents/agent_paper_B-workers/compute` is ACTIVE
  (`compute-20261209-round155` @ `b787b04b9`): 320 staged entries, 550 untracked top-level entries
  (664,892 files), 26.6 GiB; it must not be copied or touched until the round ends.
  `/private/tmp/pb-compute-274-code` (the `compute/20261213-02` code worktree) and
  `/private/tmp/pb-compute-90` (this report worktree) are ACTIVE for the same reason.
- **The whole `.compute-supervisor` tree is KEEP** (3.3 GiB, 39 inventoried entries): journal,
  `round.json`, intents, evidence and resume state. Its `round.json` sha256 is
  `484a1b874ded620690b4cdaf4a13ec09dd9fe68a5a971be42742243042ccaefe`; it is not to be moved.
- **Most scratch is safe to copy/verify/remove after the round:** 118 of 124 `/private/tmp/pb*`
  top-level paths are DONE (about 9 GiB); 40 of 68 legacy `.claude*` worktrees are DONE (about
  17 GiB). Every path with uncommitted work or local-only commits is KEEP, not DONE.
- **Unknown Git state is never called DONE.** 11 old worktrees returned `?` for `git status`
  (timeout or missing link); they are KEEP and listed below. Three `compute/.worktrees/*` paths also
  have a dirty=1 index entry that is a lock/status file, not a code change, but they are KEEP until
  their owner pushes or the migration executor verifies them.

## Method

A read-only script (`evidence/inventory.py`, sha256
`ee59c2a2675a480e45070ce66113cdc06e7666f26d856ca38c6eb02727303f94`) enumerated, at
`2026-12-13T01:20–01:31Z`:

1. the assigned worktree and its hidden/deliverable children;
2. every entry in `.compute-supervisor` and every registered worktree below it;
3. every `/private/tmp/pb*` top-level path;
4. the registered and unregistered legacy `.claude-worktrees` / `.claude/worktrees` entries under
   the research repo.

For each it ran `du -sk` and, where a Git link exists, `rev-parse --git-dir`, `rev-parse --short
HEAD`, `symbolic-ref`, `status --porcelain`, `diff --cached --name-only` and
`rev-list HEAD --not --remotes --count`. It made no write outside its own output file. `ACTIVE`
means "this round is writing it"; `KEEP` means "do not remove until a named condition is met";
`DONE` means clean and no local-only commits.

## ACTIVE — do not touch until this round ends

| Path | Size | Ref | Why |
|---|---:|---|---|
| `/Users/wongdowling/Documents/agent_paper_B-workers/compute` | 26.6 GiB | `compute-20261209-round155` @ `b787b04b9`, 320 staged / 550 untracked entries | assigned research worktree; index preserved as found |
| `/private/tmp/pb-compute-274-code` | 0.46 GiB | `compute-20261213-02-batch-host-adapter` @ `70ba7fcee` + uncommitted WIP | `compute/20261213-02` delivery in progress this round |
| `/private/tmp/pb-compute-90` | <0.01 GiB | `compute-20261213-90-storage-inventory` @ `4ea0b695f` + this report | this inventory delivery |

The supervisor journal directory is being appended by the recorder as this round runs; it is KEEP,
not ACTIVE, because the recorder is not a worktree the migration executor may move.

## KEEP — preserve, and why

### 1. Compute ledger, resume state and evidence (all of `.compute-supervisor`, 39 entries)

All 39 inventoried entries under `.compute-supervisor` are KEEP. This includes the top-level
`round.json`, the 85 recorded intents since 9 Dec, the round/evidence directories, the harness
checkouts `harness-0af0a49c` and `harness-100dd560`, and the `deliver*` worktrees that still carry
uncommitted report edits. **The whole tree must stay at its current path** (author, 13 Dec). Key
sha256: `round.json` `484a1b87…`.

### 2. Unpushed or dirty Compute worktrees

These are under paths Compute created. They are KEEP because each has uncommitted entries or local
commits not on any origin branch; the coordinator's migration copy should preserve them, not remove
them. `?` means the Git query timed out or the link failed; unknown is treated as KEEP.

| Path | Size | Ref | Dirty / staged / unpushed |
|---|---:|---|---|
| `compute/.worktrees/a03-preflight-review` | 0.33 GiB | `compute-20261202-08-…-review-r3` `50fe9fdef` | 1 / 0 / 0 |
| `compute/.worktrees/a4-host-check-20261210` | 0.38 GiB | `compute-20261210-a4-host-check` `c52e5c609` | 1 / 0 / 0 |
| `compute/.worktrees/a4-host-check-review-final-20261210` | 0.14 GiB | detached | ? / ? / ? |
| `compute/.worktrees/a4-preflight-20261211` | 0.38 GiB | detached `420266e22` | 1 / 0 / 0 |
| `compute/.worktrees/compute-20261212-01` | <0.01 GiB | `compute-20261212-01-test-release` `770463d55` | 3 / 0 / 0 |
| `compute/.worktrees/compute-e2-route-20261202-02` | 0.35 GiB | `…-e2-route-supervisor` `4e7b5c310` | 2 / 0 / 0 |
| `compute/.worktrees/d3b-attempt03-prep` | 0.38 GiB | `compute-20261209-d3b-attempt03-conditions` `06b350e81` | 5 / 0 / 0 |
| `compute/.worktrees/d3b-audit-preflight` | 0.38 GiB | `compute-20261208-d3b-audit-preflight` `e5c5fe08e` | 2 / 0 / 0 |
| `compute/.worktrees/d3b-env-receipt-20261208` | 0.37 GiB | `compute-20261208-d3b-env-receipt` `43b9415d0` | 3 / 0 / 0 |
| `compute/.worktrees/e2-fix-20261202-review` | 0.33 GiB | `…-recovery-fix-review` `4faf8b6a3` | 4 / 1 / 1 |
| `compute/.worktrees/e2-parent-028819b72` | 0.33 GiB | detached `028819b72` | 1 / 0 / 0 |
| `compute/.worktrees/e2-parent-4e7b` | 0.33 GiB | detached `4e7b5c310` | 1 / 0 / 0 |
| `compute/.worktrees/exp1` | 0.33 GiB | `compute-20261206-03-qwen4-exp1` `4e6d64505` | 1 / 0 / 0 |
| `compute/.worktrees/kev-decision-value-20261207` | 0.36 GiB | `compute-20261207-02-kev-decision-value` `118017c70` | 1 / 0 / 0 |
| `compute/.worktrees/r246` | <0.01 GiB | `compute-20261212-round246` `3b2fb45cc` | 1 / 0 / 0 |
| `compute/.worktrees/report-20261201-07` | <0.01 GiB | `coord-compute-report-20261201-07` `06c0e0533` | 1 / 0 / 0 |
| `compute/.worktrees/report-20261202-03` | <0.01 GiB | `coord-compute-report-20261202-03` `ab3248b0b` | 1 / 0 / 0 |
| `compute/.worktrees/round244` | <0.01 GiB | `compute-20261212-round244` `baacf25c6` | 1 / 0 / 0 |
| `compute/.worktrees/round248` | <0.01 GiB | `compute-20261212-round248` `7ec431086` | 1 / 0 / 0 |
| `/private/tmp/pb-main` | 0.40 GiB | detached | ? / ? / ? |
| `/private/tmp/pb-report-272` | 0.01 GiB | detached | ? / ? / ? |
| `/private/tmp/pbw-compute` | 0 | detached | ? / ? / ? |
| `/private/tmp/pbw-d3b-launch` | <0.01 GiB | detached | ? / ? / ? |
| `/private/tmp/pbw-harness-pin-9bb41680` | 0.03 GiB | detached `9bb4168` | 0 / 0 / 7 |

`compute/.worktrees/a4-host-check-review-final-20261210` is not a registered worktree and has no Git
HEAD; it is a preserved scratch copy and is KEEP.

### 3. Legacy `.claude*` worktrees with local-only work

These sit under the research repo and are surfaced for the coordinator so they are not removed
blindly. Some are Compute/predecessor operations; some (`paper_B_manuscript`, `main-merge`,
`local-20261026`, `agent-*`) belong to Writer/Coordinator/Local and should be handled by that role's
inventory, not by Compute.

| Path | Size | Ref | Dirty / unpushed | Owner note |
|---|---:|---|---|---|
| `.claude-worktrees/b1-diag-20261109` | 0.10 GiB | detached `7b08c2ad5` | 0 / 12 | predecessor Compute |
| `.claude-worktrees/b2-postrun-review-20261115` | 0.10 GiB | detached `5c3ff87a5` | 3 / 0 | predecessor Compute |
| `.claude-worktrees/c3-pool-28oct` | 0.16 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/c3prep-28oct` | 0.16 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/codex-flatten-r1-20261126` | 0.27 GiB | `codex/flatten-r1-20261126` `417a32547` | 0 / 2 | not Compute |
| `.claude-worktrees/e1-amend-run-review-20261117` | 0.20 GiB | detached `7f1e09aa8` | 1 / 0 | predecessor Compute |
| `.claude-worktrees/exam-runbook-26oct` | 0.09 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/hk2-ops-20261109` | 0.16 GiB | `hk2-ops-20261109` `5021eba70` | 0 / 6 | predecessor Compute |
| `.claude-worktrees/htc-image-v2-20261115` | 0.16 GiB | `htc-image-v2-20261115` `cbd0238e3` | 21 / 0 | predecessor Compute |
| `.claude-worktrees/layout-27oct` | 0.10 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/local-20261026` | 0.10 GiB | `local-20261026` `7c8449b0f` | 1 / 0 | Local |
| `.claude-worktrees/mac-b1-diag-20261109` | 0.01 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/main-merge` | 0.09 GiB | detached `bc31e15e0` | 482 / 0 | Coordinator |
| `.claude-worktrees/main_t1_host_reports_20261121` | 0.27 GiB | `main-t1-host-reports-20261121` `f86980eb7` | 1 / 0 | predecessor Compute |
| `.claude-worktrees/ms-28oct` | 0.10 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/ops-b1-20261109` | 0.10 GiB | `ops-b1-20261109` `d1d306873` | 0 / 4 | predecessor Compute |
| `.claude-worktrees/ops-tasl-20261116` | 1.68 GiB | `ops-tasl-20261116` `9253192f2` | 65 / 0 | predecessor Compute |
| `.claude-worktrees/paper_B_manuscript` | 3.23 GiB | `main` `5cc66c5` | 322 / 0 | Writer/manuscript repo |
| `.claude-worktrees/paper_B_manuscript-editorial` | <0.01 GiB | `codex/paper-b-prose-pass-20261127` `38c26aa` | 0 / 3 | Writer |
| `.claude-worktrees/paperc-eint-paired-fork-20261127` | 0.09 GiB | `codex/paperc-eint-paired-fork-20261127` `437139fed` | 0 / 1 | Paper C design |
| `.claude-worktrees/s2c3-driver-20261116` | 0.20 GiB | `s2c3-driver-20261116` `c545852c7` | 1 / 0 | predecessor Compute |
| `.claude-worktrees/s2c3b-live-20261116` | 0.17 GiB | `s2c3b-live-20261116` `21b9f70d4` | 1 / 0 | predecessor Compute |
| `.claude-worktrees/track-h-25oct` | 0.09 GiB | detached | ? / ? | predecessor Compute |
| `.claude-worktrees/trackp-h200-20261118` | 0.16 GiB | `trackp-h200-20261118` `c33aa647c` | 21 / 0 | predecessor Compute |
| `.claude-worktrees/trackp-p3a-code-20261116` | 0.10 GiB | `trackp-p3a-code-20261116` `8662e3599` | 4 / 0 | predecessor Compute |
| `.claude/worktrees/agent-a00499b470397a8d0` | 0.26 GiB | `mac-g5-audit-hosts-20261127` `497884d5f` | 3 / 0 | Mac/coordinator review |
| `.claude/worktrees/agent-a67dd490fc0f72ac1` | 0.26 GiB | `mac-g5-student-t-20261127` `b9bc00fc7` | 5 / 0 | Mac/coordinator review |
| `.claude/worktrees/agent-a73feeb84023754a0` | 0.26 GiB | `mac-p3-split-v2-20261127` `18ea64e6b` | 5 / 1 | Mac/coordinator review |

I pushed none of these branches: their ownership is not unambiguous, and pushing another role's
branch is not a read-only inventory action. The coordinator can copy them and let each owner decide.

## DONE — safe to copy, verify and remove from the internal disk

Counts from the TSV (the TSV is authoritative; this is the summary):

| Category | DONE | KEEP | ACTIVE | Approx. size |
|---|---:|---:|---:|---:|
| `/private/tmp/pb*` top-level worktrees and scratch | 118 | 5 | 2 | 9.0 GiB |
| Legacy `.claude*` worktrees under the research repo | 40 | 28 | 0 | 17.2 GiB |
| Compute `.compute-supervisor` entries | 0 | 39 | 0 | 3.3 GiB |
| Assigned worktree and its hidden worktrees | 0 | 19 | 1 | 26.6 GiB |
| Other top-level paths (see TSV) | 5 | 0 | 0 | small |
| **All inventoried rows** | **163** | **91** | **3** | **about 54 GiB** |

A DONE row is clean (`status` empty) and has zero commits outside the remote branches; examples:
`/private/tmp/pb-a2-suite-base`, `/private/tmp/pb-a2-suite-tip2`, the old `pbw-suite-*` trees, and
the empty `pb*` scratch dirs. The full list is `evidence/inventory.tsv`, column `status`.

## Evidence that must be preserved (sha256)

| Item | sha256 |
|---|---|
| `.compute-supervisor/round.json` | `484a1b874ded620690b4cdaf4a13ec09dd9fe68a5a971be42742243042ccaefe` |
| `evidence/inventory.tsv` | `f4eae5ce412fc60ba84d38b022cfae0c41b734861a7eb998e63af332a3108919` |
| `evidence/inventory.py` | `ee59c2a2675a480e45070ce66113cdc06e7666f26d856ca38c6eb02727303f94` |
| `evidence/preserved.sha256` | `6d31d2cb95cd0da54d6261f7315a1bcdb1ff3946e68cba3ae65b89779a007df8` |
| `evidence/SHA256SUMS` | see the file in this report directory |
| `origin/coord/compute` base | `4ea0b695f1d1b125d5e82d2ecdc517bccb0a0535` |
| `origin/main` base | `66cd5088c6a48c4cbc97874e597ecd0d9f673671` |

The attempt-2 release receipts and record (`5cdc1989…` / `ac08fce0…` / `18f2fb90…`, branch
`compute-20261212-268-release-record` @ `c8d4a6e8`) were re-verified by report 274 at 00:54–00:56Z
and are unchanged by this read-only round; they remain on their hosts and in the record branch.

## What I decided alone

- I treated every path whose Git state could not be read (`?`) as KEEP, not DONE. A timeout is not
  evidence of cleanliness.
- I included the non-Compute legacy worktrees as KEEP rows so the coordinator does not mistake them
  for Compute scratch, and marked their owner note instead of touching them.
- I did not push the old unpushed branches; the card says "push what you can push", and only this
  report branch is unambiguously mine.

## What happens next

This is a report-only card. `compute/20261213-02` (batch host adapter) is the next ready Compute
card; its WIP branch is ACTIVE and is resumed in this same round. `compute/20261212-01` stays
complete/pending publication; `compute/20261210-02` stays blocked on the combined coordinator
tier-E review and the author's smoke signature. The migration remains the coordinator's to execute;
Compute will move or delete nothing until STATE.md says "migration closed".
