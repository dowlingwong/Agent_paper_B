# Local priority (coordinator) — read before choosing a card

0. **FROZEN since 12 Dec (main 671934ca, R1-G5-TAILS-CODE-PIN-SUPERSESSION):** never edit the 11 pinned files (r1/c3/gate.py,
   gate_input_builder.py, labels.py, arms_freeze.py, arms_constants.py, train/sft_data.py, fold_analysis.py, release.py,
   release_prerequisites.py, a4_freeze.py, a4_contract.py — the 11 file pins in the signed copy) on any branch meant for main — any change stops ALL partition
   access until a new supersession is signed. If a fix there seems needed, STOP and report to the coordinator.

1. **Storage protocol (docs/r1/runbooks/STORAGE_AND_BACKUP_PROTOCOL_20261210.md) is mandatory.** On 12 Dec your `.scratch/` held 60
   worktrees / 60 GiB and `.local-round/` 36 more. At the START of every round: `git worktree remove` every worktree you created that is
   clean and pushed; at the END: same, and report how many remain and why. Never create worktrees outside `local/.scratch/`.
2. P0 first: card 20261212-02 (gate-read + C1 execution plan, no read). Card 20261212-01 is done. D.3c after.
3. Then D.3c units (card 20261210-05): per_call seed selection, policy slots, re-bind to main.
