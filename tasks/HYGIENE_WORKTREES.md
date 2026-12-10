# Worktree hygiene — standing rule for all workers (coordinator, 10 Dec 2026; author asked for no more zombie files)

Disk on the Mac was at 100 % (7.4 GiB free); `agent_paper_B-workers` held 393 registered worktrees (342 under compute/, 28 under local/).
From now on:
1. Create temporary worktrees/clones only under ONE scratch dir per role: `agent_paper_B-workers/<role>/.scratch/` (never new top-level
   dirs, never `.worktrees/` + `.local-round/` + `.wt-*` side by side).
2. As soon as a task branch is pushed (or a review is pushed), remove its worktree with `git worktree remove <path>` (then
   `git worktree prune`). Never leave a review/inspect/base worktree behind.
3. Before ending a round: list your worktrees; remove every clean + pushed one you created; report the count left and why.
4. Large outputs (suite basetemps, logs) go to your scratch dir and are deleted at the end of the round unless they are evidence.
5. Never remove another role's worktree or anything with uncommitted/unpushed work; report it instead.
The coordinator checks worktree count and free disk every day and reports it in one line.

## Superseded by the adopted protocol (10 Dec 2026)
Follow `docs/r1/runbooks/STORAGE_AND_BACKUP_PROTOCOL_20261210.md` on main (0b303864): evidence vs scratch; scratch only in
`agent_paper_B-workers/<role>/.scratch/`, removed when pushed and by the end of each round; non-git evidence in
`~/PaperB_evidence/<YYYYMMDD>/<task-id>/` with SHA256SUMS, named under `Evidence:` in reports; the coordinator backs up to
`/Volumes/mac_mini_backup/paperb_evidence/` daily. Workers never write to the external drive.
