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
