# Local 20261212-02 — P0 prep: the single primary gate read + full C1 (NO read yet)

After the author's ruling on release attempt 2, the receipts (docs/r1/reports/release_20261212/, branch compute-20261212-268-release-record
c8d4a6e8) land on main. The primary gate is then read ONCE (both tiers' receipts; preregistered STOP + single-read rules), and full C1 runs
on T0. Signed rows needed: primary gate — R1-SWEEP2-PREREG, R1-BX-D8-CONFIRM-V31, R1-ARMS-FROZEN-CONFIRM, both test rows; full C1 —
R1-POSTFREEZE-READS-CHOICES, R1-POSTFREEZE-C1-UNIT5-CONFIRM, R1-S2-LABELS-TEST-RELEASE (see docs/r1/proposals/C3_TEST_RELEASE_ROWS_DRAFT_20261212.md).

Prepare, without reading any test/evaluation value:
1. The exact execution plan for each read: entry point (d3_gate_output / gate.py / c1_rates …), checkout rules (published main descending
   from 70ba7fce; the 11 supersession-pinned files unchanged), inputs (receipt paths + hashes), outputs and where they are committed, how the
   single-read guard is enforced in code (what prevents a second gate read), STOP rules, and what is printed.
2. Run the entry points against SYNTHETIC fixtures only (or existing tests) to show the guards fire: missing receipt, second read, wrong
   receipt hash, pinned-file drift. Report test counts (no SKIP of required tests).
3. List anything that needs a coordinator/author line before the read (if the preregistration already authorizes it, cite the row).
Do NOT edit any of the 11 pinned files. Push the plan as docs on a branch; report. The coordinator routes tier-E review of the plan.

## Coordinator tier-E review (review-20261212-gate-plan-claude @ 796e62ca): CHANGES REQUIRED @ cc273026 — fix now (P0)
1. `r1/c3/d3_gate_output.py` (unpinned) refuses the real rows: "test release rows differ on split_sha256" (T0 = P3 v1 b5967dd7…, T1 = v2
   4dd46796…; record split = v2; stage_inputs compares G.5 split to T0). Fix: compare split per tier (T0 v1, T1 v2, record split = T1's),
   check v2's T0 assignment equals v1's, record both splits in build.json. Add a test WITHOUT stubbing `_release_record`, and record one
   passing `_release_record()` run on published main 70ba7fce (values-free).
2. Single read: write the operator rules into plan + execution template — one host + one checkout; no direct `python -m r1.c3.gate`; `git
   fetch` before each capture; primary first; never move/delete the capture dir; publish each capture immediately; step-5 review = hashes
   only. Where cheap, also enforce in the wrapper (fetch before the "already published" check).
3. Bind receipts: stage_inputs must check each RECEIPT.json hash against the plan §3.2 values and the committed RECEIPT_*_test.json
   (5cdc1989… / ac08fce0… / 18f2fb90…) before staging, and record receipt + prediction hashes in build.json.
4. Minors: §7 step-6 wrapper hash typo (59d15d46…9ad9d79adf9d8540ea471a77ab); fetch origin/c1-chain-checkout-20261210 on the gate host;
   state PRE-SECONDARY step-7 reads (A4 etc.) are out of scope.
Do NOT edit the 11 pinned files. Matched full suite + worker review; push; the coordinator merges after the author's ruling (main is held).
C1 remedy A (side-branch rebind) comes AFTER the gate fix — separate card later.
