# compute/20261216-04 — P0 · §4A matched intervention: cost and capacity for independent starts (tier 2, desk + read-only)

Science is designing the comparison now (case 20261216-b-4a-matched-design-v1). Give it numbers from what we already paid; do not wait for the design.
1. From the D.3a/D.3b and D.3c smoke records (released or operational metadata only): per campaign wall time, GPU-hours and CPU-hours split into proposer, worker runs, sidecar, terminal audit (10 paired
   seeds), overhead and retries; manager calls; tokens; failure and re-attempt rates. Give median and range by task. Name each source file. Mark unmeasured items as unmeasured.
2. Cost table for N = 56, 126, 252, 420 independent starts (paired across arms) and 2, 3, 4 arms at W = 20 and ≤ 80 manager calls, on the seven T0 tasks.
3. Capacity: which hosts can hold the proposer (Gemma 4 31B-it), the workers and the audits while all arms of one start share a GPU model (R1-HOST-FREE). Give calendar days at realistic concurrency with
   TASL-2/Ada down, and again with them back. Say whether dual-v100 can carry the CPU audits.
4. Fresh start seeds: list the T0 seed ranges already used or reserved (train/dev/test, D.3, HPO-REF, budget pilot, Paper C) and propose a disjoint block. Reserve nothing.
Done when: one table file that Science can cite, under 40 kB, no outcomes beyond already released aggregates. No campaign, smoke or service start.

**Rules for this card.** R1-BC-THREE-TIERS: tier 1/2 work needs no Science review, no signature and no formal review loop; run the affected tests and
report. Anything meant to support a paper claim is tier 3 and waits for its Science stage. No new worktree (321/32, additions frozen) and no local branch:
use the slot named in STATE.md "Slots" after you confirm your own release and run `tools/worktree_budget.py --check-reuse`. Push detached HEAD to the remote
task branch. Deliver partial results as soon as they exist. If this card blocks, report the blocker once and take the next card in the same round.

## 16 Dec addendum — price the accepted design (reports/20261216-4a-design-ruling.md §6 and §9)
1. Variance pilot, priced separately: 56 starts × 2 arms = 112 campaigns, ≤ 2,240 worker runs, ≤ 8,960 manager calls, 2,240 audit fits. Confirmation at N = 112, 168, 210, 252, 427 starts with A = 3 and 4 (add the optional T arm as one more). Include retry and setup
   allowances and the calendar days from a realistic start to the last audit, against 22 Jan AoE.
2. DEV_PROJECTION: the calibrated A5 dev parent 114ed39e…14a10f is on Ada (unreachable). Check by recorded path and SHA-256 whether a verified copy already exists on a reachable host (candidates: the a5_four_arm_pinned_dev_20261208 replay inputs,
   p4_phase2_exports_20261207 on deepthought). Hash and locate only; do not decode, never touch 662991fa….
3. SEEDS: propose disjoint blocks for pilot, confirmation and audits (metadata only).
