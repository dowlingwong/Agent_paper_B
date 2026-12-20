# compute/20261219-75 add. 118 · missing-data rule rev 3: the two r2 amendments only (CPU only)

for: coordinator (to send to Science once, recheck of the two amendments only)

- **Task.** compute/20261219-75, add. 118 (14:33 CET). The card is from origin/coord/coordinator 6aa9c7a19. The
  ruling is `reports/20261219-sci-packets/B4F_MISSING_DATA_RULE_R2_SCIENCE_RULING.md` (sha256 `95a823d7…13cc5417`,
  request digest `8f240b16…9ef31f8f`). The report is based on origin/coord/compute 1d9604744.
- **GPU: none. Ada: no contact.** No submission, no lease, no journal intent, no code change. The ledger is
  unchanged: 3,233.254 GPU-s charged, 63,018.746 GPU-s of the increment left.
- **Deliverable:** `MISSING_DATA_RULE_DRAFT.md` rev 3, plus `rev2_to_rev3.diff` (unified diff against rev 2 for the
  recheck). Rev 2 in `reports/20261220-75-117-missing-data-rule/` stays as published; its `memory_facts.py` and
  `memory_facts.out` are referenced, not copied.

## The two amendments

1. **F6 / item 2.**
   - The field table now says: every unresolved F1–F9 field, `TO FILL` or `OPEN`, blocks exposure; no interim value,
     no fallback. F6 is marked "OPEN (blocks exposure)".
   - F6 is now "tolerance T" for the bound UUID **and** the planned context configuration.
   - Item 2 tests `U > T` with `U = card memory.used − F5 frozen idle baseline − Σ verified own-process memory`.
     Only memory of processes positively reconciled as ours is subtracted; foreign or unknown memory never is.
   - Foreign or unknown occupancy invalidates independently of `U` (stated explicitly).
   - **Deleted:** the interim fallback "while F6 is open, any unattributed memory above the baseline F5
     invalidates".
   - Facts section: the 8 MiB excess is described as a single-context snapshot observation only (other users'
     single-context cards); own-context residuals and additivity are stated as unverified. Rev 2's sentence that
     "each of our own compute contexts adds about 8 MiB" is removed.
2. **Item 4.** Late detection now needs both (a) the clean post-endpoint sample with no gap, as necessary
   corroboration only, and (b) independent isolation and coverage evidence that the earliest possible onset is
   strictly after the endpoint, allowing for timing uncertainty. A clean poll alone is not enough; uncertain overlap
   leads to whole-span invalidation, dependent invalidation through F7, paired omission and the first-invalid-span
   STOP. Containment and settlement stay binding.
   - To carry the timing allowance, F1 is renamed "Clock and timing uncertainty" and also freezes that allowance.
     No new field was added; F1–F9 numbering is unchanged.

Nothing else changed in substance: roster, paired omission, m = 0 STOP, sizing and reporting are rev 2 text.
The implementation-gap list for Local was updated to match: the code's `unattributed` subtracts every listed pid's
memory (not only verified own), uses a 16 MiB constant instead of a frozen T, and has no late-detection path.

## Tests

- No code changed, so there are no affected tests and the full suite was not re-run. The code tip stays
  3ad517e9c. The gap statement about `unattributed` was checked against `attribute()` at 3ad517e9c
  (`listed` sums `used` over own, foreign and unknown pids).

## Housekeeping and next

- Zero new local branches and zero worktrees. The files were written in `.compute-supervisor/work-rbc-75-add118`
  and published from the fetched origin/coord/compute tip through a private index. No inherited temporary local
  name was created. The worker home stays on its inherited branch, and its staged changes are untouched.
- **Next:**
  - The Coordinator sends rev 3 to Science for the recheck of the two amendments only.
  - The owner decides the isolation route, the fresh 2b and the 89.254 GPU-s shortfall.
  - Local reviews 3ad517e9c; no code change until the route and the review.
  - Compute stays off the GPU.
