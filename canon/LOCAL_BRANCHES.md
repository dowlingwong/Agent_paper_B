# Local Git branches for Papers B and C

R1-LOCAL-BRANCH-LIMIT applies to the shared research checkout and all its linked worktrees.
Keep **at most 20 local branches** in total. Count `refs/heads/*` once per common Git directory.
Remote-tracking refs, tags, archives and detached worktrees do not consume a branch.
Keep `main`, all `coord/*` names and author branches. The manuscript, harness and cluster clones are separate.

## Deliver without adding local branches

At startup and before a task, report, retry, review or handoff, read this file from the fetched
`origin/main`. Run `python3 -B tools/local_branches.py` from the current research checkout at that
revision. Use the published helper path from the primary checkout if your checkout is older.
Follow [the shared worktree budget](WORKTREES.md) even when no new branch is created.
Apply this rule to delegated reviewers and recovery rounds too.

1. Use a clean, isolated **detached** task worktree. Every agent, including the Coordinator, creates
   **zero** new local branches, even below 20. Use explicit commit IDs for approved bases and launches.
   Keep the required task or review branch on GitHub. Never repurpose the author's checkout.
   Reuse a released, clean, detached scratch worktree when the card permits it. Polls need no
   checkout. Keep the existing fresh-directory rules for evidence and isolated reviews.
2. Push the exact commit to its assigned remote destination. Verify the advertised SHA before leaving
   the worktree. On rejection preserve the commit, fetch and reconcile. Never force a push.
3. For reports start from the latest `origin/coord/<role>`, then push to that role's existing
   `coord/<role>`. Only the holder writes `coord/coordinator`. Keep one writer per destination.
   Heartbeats and idle polls need no new task branch. Preserve any mandatory report.
4. Report the task ID, remote destination, full delivered SHA, review result and any remaining local
   temporary name or `none`. For an inherited temporary checkout, its owner may detach at the same
   SHA only after acceptance, durable publication and release of every dependency. Confirm the
   worktree is clean, including staging and untracked files. Leave dirty, busy, locked, primary or
   uncertain worktrees intact. Never remove a worktree or discard files to meet the limit.

The following example applies only when admission is available and the card requires isolation.

```sh
python3 -B tools/worktree_budget.py --add "$work" --base "$base_sha" --purpose routine
# Complete the assigned work, commit and check it in this worktree.
git -C "$work" push origin "HEAD:refs/heads/$task_branch"
git ls-remote --refs origin "refs/heads/$task_branch"
```

## Acceptance and automatic collection

Only the current Coordinator collects local names. At acceptance, confirm the worker has released
the branch, all required reviews and checks passed, and no open card, run, recovery or release needs
the name. Verify the exact commit is reachable from the published research `main` for deliverables
or its permanent `coord/<role>` branch for messages. A push, elapsed time or review verdict alone
does not qualify. Preserve STOPs, unresolved revisions, superseded work without a durable copy,
unpublished commits, and branches needed to reproduce a signed run.

For each eligible **local** temporary name, append a row in the same queue update as acceptance,
in `reports/local-branch-acceptance.tsv` on `coord/coordinator`. No header. Five tab-separated fields
in order are `ACCEPTED`, card ID, short local branch name, full 40-character SHA and published
destination (`main` or `coord/coordinator`, `coord/local`, `coord/compute`, `coord/writer`).
Use `HOLD` to suspend a pending receipt before reopening a case. The last row per name controls.
Normal detached deliveries need no row. Only dated agent task, report or review names and
`tmp/<role>/<slug>` qualify. Leave unrecognized names to the author.

Immediately after publishing acceptance, on takeover and on each existing 30-minute inspection,
run the following from the shared research repository using the helper from published main.
Supply the actual session UUID. No per-branch author confirmation or second timer is needed.

```sh
git fetch origin
python3 -B tools/local_branches.py --collect --holder "$SESSION_ID"
```

The helper checks the live holder and queue, remote destination, branch SHA and all linked worktrees.
It moves eligible names to `refs/archive/paperb-accepted/<sha>/<name>` in a Git transaction.
It does not push, edit files, detach worktrees or prune history. Reruns skip completed receipts.
Record the before/after counts, archived names, blockers and owners in the existing inspection log.
When no receipt exists, still report the count. Exit 2 means more than 20 heads remain. Exit 1 means
a check failed. On either, reconcile immediately, alert the author with unresolved names and keep
independent work detached. Never evict arbitrary branches. Recheck at the next inspection.

To inspect a saved tip without consuming a branch, use
`git show "refs/archive/paperb-accepted/$sha/$name"`. The author can restore a free name with
`git branch "$name" "refs/archive/paperb-accepted/$sha/$name"` if there is room under the cap.
A restored name with that archived SHA is protected from replay.
