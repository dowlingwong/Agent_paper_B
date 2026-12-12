# Local priority (coordinator) — read before choosing a card

1. **Storage protocol (docs/r1/runbooks/STORAGE_AND_BACKUP_PROTOCOL_20261210.md) is mandatory.** On 12 Dec your `.scratch/` held 60
   worktrees / 60 GiB and `.local-round/` 36 more. At the START of every round: `git worktree remove` every worktree you created that is
   clean and pushed; at the END: same, and report how many remain and why. Never create worktrees outside `local/.scratch/`.
2. P0 first: card 20261212-01 (release path + G.5 code-pin supersession draft) — before D.3c.
3. Then D.3c units (card 20261210-05): per_call seed selection, policy slots, re-bind to main.
