# local/20261208-01 — P.4 phase 2 addendum: A5-family predict-only package (Paper B mainline; prepares an author signature)

Arm pins merged on `main` `79340a7e` (Claude review `P4_PHASE2_ARM_PINS_CLAUDE_REVIEW_20261207.md` ACCEPTED WITH MINORS @ 3b801b50). Runbook
`DEEPTHOUGHT_T0_ARMS_RUNBOOK_20261123.md` II-P5 requires, for each A5-family arm (A5 kev-4b/pooled, the other Kev base, the Qwen controls, the 9
fold A5 arms — 13 arms), a predictions file `{"schema": "r1_c3_arm_predictions/v1", "predictions": {proposal_id: 12 probabilities}}` covering
**every gate-source proposal including test proposals**, at the frozen checkpoint and temperature, plus its PRE-SELECT A record, "produced by a
signed P.4 evidence phase whose code commit is on main". P.4 phase 2 wrote dev predictions only; no predict-only path exists. The checker
refuses a record without these files.

Prepare, for the author's signature (do not run anything on test proposals before a signed note and PLAN row exist):
1. A predict-only path (in the P.4 launcher or a sibling script): loads each pinned `best/` tree, verifies `best_tree_sha256`,
   `best_manifest.sha256`, `temperature_sha256` and the staged-weight digests from the merged pins, scores the gate-source proposal set
   (features/prompts only; **no labels are read or needed**), applies the frozen temperature, writes the predictions file and a receipt
   binding pin, inputs manifest and output hashes. Refuses any training, selection or calibration; refuses any label path. Tests.
2. The PRE-SELECT A records derived from the committed selections (no GPU).
3. Package: inputs manifest (which proposals; how test proposal features are read without labels — cite the sealed-reader rules and
   R1-T1-LABELS-UNSEAL scope), GPU estimate for 13 arms on Ada, a signed-note draft and a draft PLAN §10 row text for the author, and an
   explicit statement that the predictions are frozen before any test label is unsealed.
4. Fix arm-pin MINOR-2 (`launch.published_main` naming) and MINOR-3 (bind the Qwen bin-token readout definition at or before the arms-frozen
   record); NITs as convenient.
Full suite base vs merge; independent tier-E review. The coordinator then brings the signature item to the author.
