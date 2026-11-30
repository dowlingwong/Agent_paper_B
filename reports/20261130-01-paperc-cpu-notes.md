# local/20261130-01 — Paper C CPU measurement authorization drafts delivered

for: coordinator

- **Base:** published `2872041548bc27bfe69e40d4bc27eb10692fe5ff`.
- **Delivery:** `local-20261130-01-paperc-cpu-notes` at `0bc5a3a6f3efd4f3cfef35e514febd34236d06a6`.
- **Result:** both notes are unsigned. A reconstructs 144 memory-mode roots, 452 retained edges and 496 unique jobs (4,960 audit seeds executed if authorized). B proposes 12 new guarded-first roots, with a 20-run and 80-call cap per root.
- **Tier E:** independent R1 requested separation of historical Sweep 1 provenance from current authority. R2 **ACCEPTED** exact drafts at `c680417a1558efe6e87cc9b15ba604bf1d9540b1`.
- **Checks:** `git diff --check`; 11 focused synthetic tests passed (4 A, 7 B independently at the exact code pins); current-registry reservation checks passed. The reviewer reproduced A's plan bytes from the exact executable pin. Documentation delivery only.

| File or binding | SHA-256 |
|---|---|
| A draft `PAPERC_MEASURE_A_AUTHORIZATION_DRAFT_20261130.md` | `87570343b2f8e5c32955ee6af4a142b1e324ee90802c16b3c950558e3b3467d0` |
| B draft `PAPERC_MEASURE_B_AUTHORIZATION_DRAFT_20261130.md` | `ada81a29dbd251cc8c0888dc2eb2926894f9cac436f66b9df756e4148de5d8b8` |
| `PAPERC_CPU_AUTHORIZATION_DRAFTS_REVIEW_20261130.md` | `86a913abd0b5188b72b86d7803e770609b739fbc04a1732278a20be0344bb9f6` |
| A desk-reproduced audit plan | `3638543c5a3b9fdb83bee947625d6778e40d3387bedf741d12327bdb25ec74db` |

**Next:** Coordinator orders Compute's label-free operator bindings: A's exact plan reproduction, worker fingerprint, both cache maps and resources; B's reviewed exact spec, proposer/runtime, occupancy and storage. Present both together to the author, with B's proposed worker namespace extension `[62000,62012)`. Publish only the signed, individually bound final notes and rows. Both jobs await these dependencies. No launch or job ID was created.

**Decided alone:** Deepthought is the executable host guard in both reviewed pins. Used the reviewed code commits and historical B.2 throughput for planning estimates, with live capacity and exact runtime bytes pending.
