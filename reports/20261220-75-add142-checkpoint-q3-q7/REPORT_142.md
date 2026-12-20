# Compute -75 add. 142 — DONE (inactive): Science checkpoint ruling Q3, Q4, Q5 and Q7 in Compute's modules; Q6 waits for Local

- **Card:** -75 add. 142, the Science checkpoint packet ruling (`B4F_CHECKPOINT_PACKET_SCIENCE_RULING.md`) in Compute's modules. Stage 0 only, everything inactive. Order kept: 140 → 144/145 → 141 → 142.
- **Code branch** `compute-20261219-75-b4f-launch-binding`, fast-forward only, no force:
  - `7854f96b2` (add. 140)
  - → `4d09ff18f` (step 1, guard)
  - → `81cb94493` (step 2, runner; progress note `13dd5e68a`)
  - → **`c5f968ba527180037d8ab02d44699961d005af9b`** (step 3, re-entry; this report)
- **Tests (Tier 2):**
  - new `test_b4f_segments_142.py`: **30 passed**;
  - affected set: **138 passed, 0 failed**;
  - **full b4f suite, once, on the final code `c5f968ba5`, run alone and detached: 1002 passed, 5 skipped, 0 failed.** The 5 skips are the known host-only cases (Ada cgroup scope ×2, Linux subreaper, /proc format, `ps` refused). At `7854f96b2` the suite was 972 passed with the same 5 skips. 972 + 30 new = 1002, so there are **zero new failing IDs**.
  - Logs: `t-new.log`, `t-aff.log`, `b4f-suite-final.log`.
- **Nothing submitted.** No remote job, no contact, no GPU. A100-Q stays held. Every STOP is kept.

## What each ruling item now does

| Item | Where | Behaviour (inactive: no launch path pauses or resumes) |
|---|---|---|
| **Q3 / I2 / I5** same-attempt re-entry | `B4FUnitRunner.admit_segment` (step 3) | **Before the claim** (a refusal here leaves the start open and untouched): the same `attempt_id` and root; the original `admission.json` must match unit, attempt, host and card; the **runtime** must equal the one in the guard's own pause record (host, card, arm order, accounting version, exclusive path, bound-launch digest, runner and guard code digests); no unit active; the ledger reconciles with this start counted as an open segmented start **at the digests the guard holds**; storage checks pass. **The claim:** `segments/<gen>/` created with `exist_ok=False`, then `UnitLink.segment_resumed`. A second resume of the same generation is a duplicate in both places. **The ladder** is the ceiling of the **original span re-based to now**, so waiting consumes its slack. Then `B4FBudgetGuard.admit_segment` |
| **Q3** journal | `UnitLink.segment_paused` / `segment_resumed` | refuses a duplicate resume, a resume that does not follow the last pause, and any pause or resume of a stopped start |
| **Q4 / I7** carried allowance | guard (step 1) | admits against 3,600 − carried and any tighter bound. **One 60 s liability per start**, not renewed. Original card and F kept. Completion and hand-back need checked. Local -83 B1 now STOPs at 3,600 in total (it was 6,590) |
| **Q5 / I8** settlement | guard + runner (steps 1–2) | `paused` is nonterminal: v2-t1 only, clean confirmed release, no STOP and no outcome. Immutable `segments/paused-NNN.json` records. Exactly **one terminal per start**, carrying every segment digest and the start total |
| **Q7** failed recovery | guard + runner (steps 1–3) | `recover_dead_unit` records `unit_stop` = the first cause. `interrupted` is refused for checkpoint refusals. **New in step 3:** a refused segment admission after its claim settles the start **stopped** through `stop_open_start`. That gives one terminal, the first `unit_stop` cause, no outcome, no further charge, a durable `refusal.json`, and `unit_stop` on the journal, so the controller cuts the start with all arms missing. It is never retried |
| **Q6 / I6** cross-route registry | — | **Not done. It waits for Local's `b4f_ownership` fixes** (add. 141 M3–M5: reconciliation after a fence, fenced cancel, one authority host). The `segments/<gen>/` claim protects one filesystem only. That is stated in the code and in the admission receipt (`registry: "Q6 pending"`) |

## Ledger: one gap closed and one bug fixed (step 3)

1. **Gap (named in the progress note):** `reconcile_attempt_directories` refused any attempt directory without `terminal.json`. So one paused start used to block **every** admission. Now:
   - a paused start's directory is recognised as an **open segmented start**, as long as its paused records are contiguous, digest-verified and from one unit;
   - it is counted at its segments' charges and **marked exposed**, so the recovery rule refuses any new attempt of that start. The test only checks that an `__a02` admission is refused; it does not pin which of the two refusals fires first (the guard's open-start check or the ledger exposure);
   - a claimed or admitted generation without its paused record is **in flight** and refuses;
   - a tampered record refuses;
   - a directory that the guard knows as closed but that has no terminal refuses.
2. **Bug found and fixed:**
   - a segmented start's `terminal.json` carries only its **last** segment in `actual_card_seconds`, so a fresh ledger scan counted only that segment (30 of 90 card-s in the test);
   - inside the one guard, `max(spent, reconciled)` hid this. A fresh or cross-route ledger would have under-counted S;
   - now the scan counts a `start_terminal` as every verified segment plus the last, and checks the terminal's segment digests against the records.
   - This lives in `b4f_guards.py` only. The shared `bc_lease_guard.py` (D.3c) is unchanged.

## Proposal only: the analysis reader (Q7; needs a reviewed analysis pin)

`b4f_analysis.unit_stop_through_settlement` should read `evidence.unit_stop` / `failed_recovery` before the status. A start with segment records and no terminal should read as `unfinished_start`, never scored. Not implemented, because it changes the reporting reader.

## Next

- **Compute:** -75 add. 146 (W2/W3 demonstrations, CPU, design and test first). Add. 146 work has started in the same clone as an uncommitted inactive module (the W1 inter-proof gate); it is reported separately.
- **Local:** -83 add. 7 (I1, I3, Q8), and `b4f_ownership` M3–M5. Q6 integrates after those fixes.
- **Science:** none needed for 142. It is a binding design implemented as proposed changes; Local's re-check comes at integration.
- **Unchanged:** no frozen pin change, nothing activated, nothing submitted, no contact.
