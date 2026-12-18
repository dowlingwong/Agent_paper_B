# local/20261218-58 — P0 · §4A confirmation: roster, exposure map, stage numbers (tier 2, no launch)

for: local · written 04:40 CET 18 Dec · beside compute -59 (deployment), which uses your roster.

Science accepted the pilot's planning N (main 18d745b3a, row R1-B-4A-VARIANCE-PILOT-RESULT, `reports/20261218-4a-pilot-result/`): **47 fresh paired starts per task, 329 in all**, every pilot start excluded, equal task weights, frozen F−X comparison, 0.20 margin, training-exposure map frozen before the confirmation, task variances and deletion sensitivity reported. Arms as in the released confirmation code (F, X, L).

1. **Roster.** `a4_confirmation_roster.build_confirmation_roster(329)` from main. Show that `validate_n` admits 329 and that no seed of it is a pilot seed, a seed of any frozen block or a seed of the LeadingOnes, A5, gate, C1 or T1 work (the scan of 17 Dec, with its list of blocks, extended). Output `roster.json`, its sha, the scan table.
2. **Exposure map, frozen.** For each of the seven T0 tasks and arm: was the task, or edits of it, in the training data of the forecaster used by F (and by L's fitted LADDER), by name and digest of the training manifests, without opening any sealed file; where the manifests do not tell, say "unknown" and why. One JSON file plus a short table; it is frozen by the stage, so no later edit.
3. **Stage numbers from records, no outcome.** Pilot per-campaign pair-hours, runs and requests (from the published receipts and the -45 reports), and from them for 987 campaigns: pair-hours (central and the hard ceiling rule of the pilot, retry column 10 %), charged runs, requests, audit fits **10 × (329 + 987) = 13,160** and audit CPU-hours (pilot 1,334.6 CPU-s for 1,680 fits), storage per root. Whether L campaigns cost less than F and X (it uses no proposer calls? say from code).
4. Everything the pilot stage record named that the confirmation must change, in one list (N, arms, ids, analysis, exports, seal and summary steps, `cmd_summary` being pilot-only).

Report on `coord/local`; files under `reports/20261218-58-…/`. No model, no root, no read of any campaign value.
