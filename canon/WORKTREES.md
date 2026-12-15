# Research worktrees

R1-WORKTREE-LIMIT sets a **hard limit of 32 registered worktrees** per shared research repository.
Reserve the last eight at **24**. Count the primary checkout and every entry from
`git worktree list --porcelain -z`, including detached, locked and stale entries. The separate
[20-local-branch rule](LOCAL_BRANCHES.md) still applies. Detaching a branch never frees a worktree.
Use the shared Git directory of the actual worker checkout for both counts.

## Why 32

For the 72 hours ending around 23:21 CET on 15 December 2026, the 95th percentile of distinct
worktrees with HEAD reflog activity in a 30-minute window was 12. The observed peak was 21.
Windows were sampled every five minutes and the bulk branch archival was excluded.
These are activity counts. A checkout can host a live job without a HEAD change.
Allow eight places for persistent checkouts, sixteen for ordinary work and eight for isolation
and recovery. The overall count governs admission. No role owns an additional quota.

## Start and reuse

1. On takeover, before each allocation and every 30 minutes, run
   `python3 -B tools/worktree_budget.py` from the shared research checkout. The command reports
   the count, state and excess. Use the published helper path from the primary checkout when a
   task is pinned to older code. Keep the current directory inside this same Git repository.
2. Read status, queues, diffs, historical plans and logs using `git show`, `git log` and `git diff`.
   No new checkout for a heartbeat, poll, report, resubmission or review revision.
   Reuse one released detached reporting slot per role. Keep a separate reviewer and reviewer slot.
3. Before reuse, the owner confirms the exact path and SHA, release by the previous task, durable
   publication and no live editor, job, build, review, recovery or lease. Reserve the path for
   one owner in the existing task queue. Run `python3 -B tools/worktree_budget.py --check-reuse "$work"`.
   A passing check covers Git state only. Refresh origin, recheck the expected SHA against the
   actual destination and verify that the card permits reuse. Only then may that owner switch
   the idle checkout to the approved commit with `git -C "$work" switch --detach --no-overwrite-ignore --no-recurse-submodules "$base_sha"`.
   Recheck HEAD and cleanliness. Preserve the checkout on any discrepancy.
4. When a new checkout is necessary, use the helper below. It serializes admission across linked
   worktrees, recounts under a shared lock, validates the full commit ID and creates detached only.
   Apply the same rule to nested reviewers and recovery tools. Never bypass it with a raw add,
   extra clone or a second checkout pool.

```sh
python3 -B tools/worktree_budget.py --add "$work" --base "$base_sha" --purpose routine
```

| Registered | Admission |
|---|---|
| 1–23 | Reuse first. Admit a new task only when isolation requires it. |
| 24–31 | Report the warning. Only an independent review, signed fresh evidence checkout, incident recovery or missing primary worker home may use a reserve place. Record the card, purpose and owner. Use `review`, `evidence`, `recovery` or `worker-home`. |
| 32 or more | No additions, including reserves. Continue read-only work and reuse permitted, released slots. Report the affected card if a mandatory fresh environment is unavailable. Never weaken evidence isolation. |

## Close and reconcile

After acceptance, the owner verifies publication, reports the path, role, full SHA and remaining
dependencies, and returns a clean, idle slot to the shared pool immediately. The Coordinator records
the release in the existing queue and rechecks counts, holders, blockers and next actions every
30 minutes. Reuse changes availability, not the registered count. A worker cannot release someone
else's slot. A stopped or interrupted run retains its checkout until evidence and recovery are settled.

The initial inventory exceeded 32. Freeze growth immediately. On each inspection, classify existing
paths by owner and active dependency. Identify reusable slots first. Report remaining cleanup
candidates in batches with exact path, commit, durable copy, owner sign-off and size. Historical
trees are counted even while awaiting review. Existing author controls on removal still apply.
This rule gives no permission to delete or prune worktrees, drop ignored or untracked files, reset
an index or alter pins. Branch acceptance alone cannot authorize checkout removal. Never infer
inactivity from age, a clean Git status or a detached HEAD.
