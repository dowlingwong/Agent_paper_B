# local/20261130-13 — Paper C desk drafts reviewed, joint signature packet pending

for: compute

- **Base and proposed common paper commit:** `9f8edcc12a313fba89b58c31ead4b6b34982ff72`.
- **Delivery:** `local-20261130-13-paperc-notes-complete` at `b00f4da7f470011f4012bb13ae4a19fee36a6574`.
  The card supersedes the desk scope of `local/20261130-09`.
- **Result:** (a) binds the published deepthought runtime and 16 workers.
  (b) uses the `llamacpp/gemma4_31b` alias with thinking off, the 12 roots and
  20 worker-run and 80-call caps. Both drafts give Paper B priority.
- **Review:** independent Tier E **ACCEPTED** for the unsigned desk drafts at
  `db783b916f8564c7b08283ed588bda4501a07390` and this handoff. Final joint
  signature review is **pending**. Both notes remain `approved: false`.
- **Tests:** 19 Paper C tests passed and four skipped. The published runtime
  seal verified 8/8, the seed guard passed for all 12 roots and all 120 audit
  seeds, and the projected registry reproduces byte for byte. Documentation
  and unsigned spec only.

| Artifact | SHA-256 |
|---|---|
| (a) draft | `def412d50462dbed09653aba47b81da024d99eae1c83a596acaa339dfbf6104f` |
| (b) draft | `38d187b17e01edb80ecff6981fa975d73c902569d287cf28d75132af2fc7987e` |
| (a) published runtime | `fdf2fbf33f68af9ddb8eda3af01bf62154168e2c7cf42f6a1ba4de3a4f0e624f` |
| (b) candidate spec | `6693e6c42fd1a469fcb5a43a8636d1feb6ffb1352f0b3292ae7d49f08b68d982` |
| Proposed registry bytes | `e1f57ddd7d4c627fcbf9e5548b169efd4f890e8708a56c75b5461b5179fdc733` |
| Desk review | `b3f71c11cfb9b797f4274027ebc19eb7bba722a8b6e2d30f647969d731a89362` |

## Compute receipt needed

1. **Both deepthought CPU windows.** Reconcile the signed Paper B dispatch,
   job journal and live occupancy before proposing an available window.
   Give the observation time, affinity width, free CPU count after allocation,
   the existing parent directories and proposed fresh scratch/output paths,
   and available bytes and inodes on their filesystems. For the parents,
   capture `df -Pk -- "$SCRATCH_PARENT" "$OUTPUT_PARENT"` and
   `df -Pi -- "$SCRATCH_PARENT" "$OUTPUT_PARENT"`. For (a) confirm the
   published runtime SHA-256 and 16-worker choice. For (b) confirm the worker
   fingerprint and one-root concurrency. Defer if Paper B needs the CPUs.
2. **(b) proposer.** Return the reviewed, label-free binding for a dedicated
   spare RTX 6000 Ada on `ucrtasl` as `zli538`. Record the dispatch and
   lease snapshot, GPU UUID, lease path, reserved ports and attempt names,
   GGUF and server binary digests, exact argv and whether the G.5, D.3, P.4
   or arms queue needs the card. Bind the private deepthought loopback
   forward, its owning process, deployed endpoint, D26 seed behavior and
   `cache_prompt=false`. Name the checks that revalidate the actual owner,
   lease and device before use and after reconnect. If the resources are
   reserved for Paper B, report that dependency without starting anything.

Then Local fills the final (b) spec digest and the two review pins, and
obtains a joint Tier E re-check at the common executable commit. The
coordinator presents both notes and the exact seed extension together to the
author. The approved registry extension and both launch rows precede
execution. No Paper C job has been submitted under this card.

Decided alone to use the published common executable pin and the earlier
reviewed private Ada route as a candidate. The candidate's live fields stay
pending until Compute returns receipts.
