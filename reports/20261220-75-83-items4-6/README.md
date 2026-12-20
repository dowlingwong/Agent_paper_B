# compute/20261219-75 add. 83 items 4 and 6: stage-condition evidence and PLAN row draft (interim)

Task: `compute/20261219-75`, add. 83 items 4 and 6, CPU only. Delivered while Local re-checks add. 86 R11 at `808ae025d`.
Branch `compute-20261219-75-b4f-launch-binding`, tip **`03b67c8d3f6f3d955801214b9f6b9ed399c04c13`** (tree `4384b3656fc7f043ba72afca741f56023bc84ab9`): one tests-only commit on `808ae025d` (new `r1/tests/test_b4f_stage_fixtures.py`, SHA-256 `f57f93f1858bdb584464bd6a44e9cf22310daf22503c2c693e01e471c0eea151`). No code change, so the executor pin `c5eed2f9…` and Local's R11 review target are unaffected.

## Files

- `stage-conditions.md`: the eight §10.4 stage conditions, each with its source, evidence and status (bound / pre-entry / open).
- `scan44.py`, `scan44.json`: the 44-seed / 88-match scan rerun at the tip against the exact registry multiset, plus the production blocks.
- `equiv.py`, `equiv.json`: final-code endpoint equivalence against every block prediction r5 quotes verbatim.
- `PLAN-row.draft.md`: the single PLAN row (item 6). Draft only; the Coordinator publishes after the exact ACCEPT.

## Results

- **Exposure (§6):**
  - Registry inventory recomputed at the tip: 110 entries, `930c4164…` (equals the bound constants).
  - The 88 matches reproduce **exactly** (multiset equal to the preserved `exposure.json` `178542b6…`). The 4 qualification starts are D.3 instance seeds 6210/6211/6212/6214; the 40 audits are their D.3 audit seeds.
  - The Paper C matches are numeric only: an index range of a separate `SeedSequence` root, disjoint streams by construction.
  - **Production blocks** (364 starts, 3,640 audits) **PASS** against all 110 registries and the §4A blocks.
  - **Open for Science:** may qualification and rehearsal replay the four D.3 instances, whose outcomes are known?
- **Endpoint equivalence (§8):**
  - 7 of 11 quoted blocks are verbatim at the tip; analysis, adapter and accounting are byte-identical.
  - The 4 changed blocks are endpoint-neutral, except two new STOP classes in the arm terminal, `worker_accounting` and `proposal_accounting`. Each suppresses an endpoint (no replacement) and never changes its value. The rebound r5 should name them.
- **Comparators and temperature (§2–3):** 12 new fixtures pin bounds exactly at 0 and +0.20, the quantum above, 12-decimal quantisation, all-equal K/P ties (DEGENERATE), a missing endpoint, the flat-objective temperature tie (→ 0.05) and the recurrence count (163). All pass.
- **Calibration (§4, open):** the five r2 output ceilings are not recorded anywhere. Proposed for (b): 128, 256, 512, 768, 1,024, with the 9,800 s ceiling and every r2 rule kept.
- **Containment (§5, open; finding):**
  - The wrapper refuses `allowed_job_duration_s` > 3,599 s for every placement, `ada_lane` included. The budget guard's unit deadline is 3,600 s. The second path is an HTCondor limit, which does not exist on Ada.
  - The priced 30,604 s rows, and even one worst-case arm (5,844 s manager time), cannot run as built. This fails closed, but the priced envelope is unreachable.
  - A per-span design is proposed: deadline F = t0 + 4 + T, the in-job dead-man at the PLAN-row span, and on Ada an independent watchdog outside the job tree (scope runtime maximum or pidfd watchdog).
  - It needs a decision before the final candidate. Compute implements once decided.
- **Chronology (§7):** r4 preceded 8g. D.3 records on the qualification seeds date from 30 Nov (error classification) and 9 Dec (per-seed tables). No K/P or production-block outcome exists. Estimand-family exposure checks against the inherited PLAN read rows are for the Coordinator.

## Tests

- All `r1/tests/test_b4f*.py` (19 files) at `03b67c8d3`: **483 passed**, 0 failed (471 + 12 new). Compute venv, clean 9bb4168 harness clone, unchanged.
- C4 is not claimed; it runs once on the final tip.

## Remote state

No remote job, no Ada contact. There is still no fresh `health.json` link, so the R6.3 place-only job waits.

## Next

1. **Decisions needed before the final candidate:** §5 containment design (Science, then Compute implements), §4 output ceilings, §6 replay eligibility of the four D.3 instances, §7 estimand-family exposure check.
2. Local's R11 re-check at `808ae025d`.
3. Then the consolidation and rebinding (item 1, two Science cards, ≤ 60 KB per extract and ≤ 145 KB per card), the R6.3 placement when a health link matches, and C4 on the final tip.
