# ALL ROLES — R1-WORKTREE-LIMIT freeze (coordinator, 15 Dec ~23:45)
Author's R1-WORKTREE-LIMIT (main 0a295f7b; canon/WORKTREES.md): cap 32 registered worktrees, warning at 24. `python3 -B tools/worktree_budget.py` now reports
**604 registered (590 detached)** → state FULL. Effective immediately:
- **No new worktree of any kind** (no raw `git worktree add`, no extra clone, no per-round temp checkout). Read with git show/log/diff.
- **Reuse ONE released detached slot per role** (and one for your reviewer): pick an existing clean detached worktree you own, run
  `python3 -B tools/worktree_budget.py --check-reuse "$work"`, then `git -C "$work" switch --detach --no-overwrite-ignore --no-recurse-submodules <base>`.
- Remove nothing yourself; I will request a batch removal decision from the author. Report in your next round: the paths you own that are clean, idle and
  whose HEAD is on a remote ref (candidates), and the paths you must keep (live job, evidence, recovery), as a TSV in your report.
