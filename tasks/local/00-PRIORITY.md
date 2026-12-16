# 16 Dec 2026 — current order for Local (supersedes everything below)

You run on DeepSeek Flash, high, through DSH. Order: local/20261216-01 (counts first) → 20261216-03 part C → 20261216-02 → 20261216-04 (§4A controllers) → 20261216-03 A/B → 20261216-05 (Paper C, P1, last). D.3c (20261215-02/-04) is P2. The 11 frozen release files stay untouched.
Follow STATE.md "Queue 16 Dec" and "Slots". The text below is history.

---

**13 Dec 11:15: you now run on GPT-6.3 Astra (medium) via Codex CLI (R1-LOCAL-RUNTIME-ASTRA). Your previous Step-5 rounds stopped at 10:59 on a budget-pool 402 — inspect local/.scratch/batch-integration-local-20261213 and your branches for unfinished work before resuming. FIRST: local/20261213-13 (author ruled option A; the fix + tier-E review are now authorized).**

# Local priority (coordinator) — read before choosing a card

-3. **CRITICAL PATH (13 Dec 10:40): the gate read STOPPED at step 5. As soon as your current suite run finishes and -12 is reported,
   do local/20261213-13 (wire the pinned T1 δ_n, fail-closed before any partition opens; desk only) before anything else. Then -14 (C1 row).**

-2. **(done) CRITICAL PATH (13 Dec 08:37): after you finish the card in hand, do local/20261213-10 (gate-wrapper minors in code) BEFORE any
   other card. The one-time gate read waits only for it. Then -12 (batch integration, your half), -04 (threshold).**

-1. **(CLOSED 13 Dec ~16:15 — you may again remove your own clean+pushed worktrees per the storage protocol; never touch protected paths: gate-read-fixes-*, gate-prep-venv, harness-100dd560, harness-0af0a49c.) Was: storage migration in progress — do card local/20261213-90 (inventory, report only) FIRST. Move/delete/remove nothing
   (not even your own clean worktrees) until STATE.md says "migration closed"; the coordinator is the only executor.**

0. **FROZEN since 12 Dec (main 671934ca, R1-G5-TAILS-CODE-PIN-SUPERSESSION):** never edit the 11 pinned files (r1/c3/gate.py,
   gate_input_builder.py, labels.py, arms_freeze.py, arms_constants.py, train/sft_data.py, fold_analysis.py, release.py,
   release_prerequisites.py, a4_freeze.py, a4_contract.py — the 11 file pins in the signed copy) on any branch meant for main — any change stops ALL partition
   access until a new supersession is signed. If a fix there seems needed, STOP and report to the coordinator.

1. **Storage protocol (docs/r1/runbooks/STORAGE_AND_BACKUP_PROTOCOL_20261210.md) is mandatory.** On 12 Dec your `.scratch/` held 60
   worktrees / 60 GiB and `.local-round/` 36 more. At the START of every round: `git worktree remove` every worktree you created that is
   clean and pushed; at the END: same, and report how many remain and why. Never create worktrees outside `local/.scratch/`.
2. **13 Dec order (coordinator b0c505ad; planning revision d24a0159):** local/20261213-01 (P0 gate-wrapper recovery; supersedes the fix list
   of 20261212-02) → 20261213-02 batch validator → 20261213-03 C1 rebind → 20261213-04 threshold → 20261213-05 information ablation →
   20261213-06 budget scaling → 20261213-07 Paper C Q2. D.3c (20261210-05) waits for the combined coordinator review — no more worker
   re-review loops on the S2 driver.
3. Never repair, delete or clean the broken `.scratch/gate-read-fixes-20261212` folder; copy from it into a fresh worktree.
