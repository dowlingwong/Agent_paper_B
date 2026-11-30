# Independent tier-E review of the Paper C CPU authorization drafts

Task ID `local/20261130-01`. Published base `2872041548bc27bfe69e40d4bc27eb10692fe5ff`.
Reviewed draft commit `c680417a1558efe6e87cc9b15ba604bf1d9540b1`.

Verdict: ACCEPTED

Acceptance covers the two unsigned desk drafts. The launch bindings still require the operator inputs and author decisions listed below.

| Draft | SHA-256 |
|---|---|
| [Measurement (a)](../authorizations/PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md) | `87570343b2f8e5c32955ee6af4a142b1e324ee90802c16b3c950558e3b3467d0` |
| [Measurement (b)](../authorizations/PAPERC_MEASURE_B_AUTHORIZATION_DRAFT_20261130.md) | `ada81a29dbd251cc8c0888dc2eb2926894f9cac436f66b9df756e4148de5d8b8` |

- I matched the key blocks against the launch guards at the exact independently reviewed executable commits, `37d938a5996a00e803f13d49adb52b89d4992eda` and `d6ac990dc449dad9262a27260a760b5a30a0b4cf`. Both commits are ancestors of published `main`. The original code review digests and exact acceptance lines, both harness pins, the classified index and sidecar digests, and the frozen C1 digest agree with the references. The guards require deepthought and the drafts carry the 16-worker ceiling and ten-free-CPU rule.
- I reproduced measurement (a)'s plan from the exact reviewed runner and the published classified Sweep 1 inputs with the pinned harness source. The output had 144 memory-mode roots, 452 retained edges and 496 deduplicated root/configuration jobs, for 4,960 seed executions. The plan SHA-256 matched `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db`. Round 1 identified ambiguity between the historical launch pin and the current provenance checkout. The revised draft gives separate `$PAPER` and `$PUBLISHED` assignments, the exact prepare command, and the runtime cache and fingerprint keys.
- Both reviewed reservation checks passed against the published registry. Measurement (a) uses audit seeds 10,900,000–10,900,719. Measurement (b) proposes instance seeds 62,000–62,011 and fresh audits 10,901,000–10,901,119. Its runtime check correctly reports that the worker/instance extension is unpublished. Measurement (b) preserves the separate measured-start charge and strict first acceptance. Twelve roots yield at most 240 charged candidate runs, 960 proposer calls and 2,520 fresh seed executions.
- Both drafts use the either/or stakes floor in R1-PAPERC-ROWS-CONFIRMED (3). Measurement (a) stratifies the first unconditional keep and uses subsequent retained increments for the floor. Measurement (b) measures keeps attributable to the guarded sequence. Both designs keep the Paper B label and evaluation partitions outside their data scope.
- Focused tests passed at the exact reviewed pins, 4 for measurement (a) and 7 for measurement (b). The final diff passed `git diff --check`. Both units are documentation. The review ran local reconstruction and tests and accessed only the published collection inputs and allowed metadata.

Compute still needs to reproduce the plan bytes and supply runtime, cache and resource attestations for (a). For (b), the author must settle the proposer, budgets and registry extension, and the operator and coordinator must supply and independently review the exact spec and runtime binding. The two `approved: false` drafts can be handed to the coordinator as a pair for those steps. Launch requires the corresponding signed notes, exact PLAN §10 digest bindings and passing guards.
