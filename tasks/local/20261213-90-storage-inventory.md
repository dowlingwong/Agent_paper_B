# local/20261213-90 — TOP PRIORITY, report only: storage inventory before the migration to /Volumes/mac_mini_backup

The author is moving historical working copies off the internal disk to `/Volumes/mac_mini_backup`. **The coordinator (session
b0c505ad) is the only executor.** You move, delete, prune or `git worktree remove` NOTHING from now until the coordinator posts
"migration closed" in STATE.md. Do this card at your next queue read (finish or checkpoint your current step first; push any unpushed commit).

Report on coord/local as `reports/20261213-90-storage-inventory.md`, a table with one row per path you own or created:
1. Path, size, whether it is a registered Git worktree (`git worktree list` from the research repo), its branch/HEAD, and whether the
   Git link works (`git -C <path> rev-parse --git-dir`).
2. Your **current checkout** (where your round works now) and every directory **still being written** (active task, running test, running
   job output). Mark these ACTIVE — the coordinator will not touch them.
3. Uncommitted changes (`git status --porcelain | wc -l`, staged count) and **local commits not on any origin branch**
   (`git log --branches --not --remotes` or per worktree `git rev-list HEAD --not --remotes | wc -l`). Push what you can push now.
4. Logs, ledgers and task records that **must be preserved**, with sha256 where they are evidence.
5. For every other path: DONE (safe to copy, verify and remove from the internal disk) or KEEP (why).

Must stay at their current paths (author, 13 Dec): your gate-wrapper fix files (.scratch/gate-read-fixes-20261212, .scratch/gate-read-fixes-evidence, .scratch/gate-read-fixes-evidence-final) and every matched-suite log.
Do not read credential files. Keep it read-only apart from pushes of your own commits. Then return to your queue.
