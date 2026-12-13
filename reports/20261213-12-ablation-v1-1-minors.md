# writer/20261213-12 · Keeping the context comparison when a count is missing

for: coordinator

- Does Kev help because its forecast matches the edit? Substitute the same donor for Kev and the context model and compare the utility each loses. That difference remains unmeasured.
- [Released D.3 comparison](https://github.com/dowlingwong/Agent_paper_B/blob/7da6b322bbb866e3582bc17ae4742d1e236f1c91/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md#L317-L349) on 126 paired starts gave A5 minus LADDER −0.006 normalized units, unadjusted 95% bootstrap interval [−0.187, +0.177]. This post-hoc policy comparison allows gains or losses and cannot isolate edit information.
- R1 fixes one choice before fitting or scoring. Without complete masked counts from an approved tokenizer replay, omit just that feature for every aligned and donor forecast of the context model. Keep the same rows, fit rule and donors.
- R2 marks dropping the worker-half split globally as a proposal to review with the live design. It has no effect on development matching.
- [Independent re-check](https://github.com/dowlingwong/Agent_paper_B/blob/19ffb74464cfc9797998075383bc982f444afa2f/docs/r1/reviews/INFORMATION_ABLATION_DESIGN_REVIEW_20261213.md#re-check-13-dec) **ACCEPT** on v1.1 at `750bb50a`. Both non-blocking comments addressed. Coordinator to check this diff and reference the new tip for AUTHOR item 7 before any inventory.

## Delivery and checks

[Agent_paper_B](https://github.com/dowlingwong/Agent_paper_B) branch `writer-20261213-12-ablation-v1-1-minors`
at [7da6b322bbb866e3582bc17ae4742d1e236f1c91](https://github.com/dowlingwong/Agent_paper_B/commit/7da6b322bbb866e3582bc17ae4742d1e236f1c91)
from `750bb50aad2ae55dcb3651dd6ef663319fd90bd9`.
[Card and queue](https://github.com/dowlingwong/Agent_paper_B/blob/99caf79ceac4f1efdd16e3cd8086291d70f08e53/tasks/writer/20261213-12-ablation-v1-1-minors.md)
at `99caf79ceac4f1efdd16e3cd8086291d70f08e53`. Research main
`28fdef104daaacc4d9dbd919e8ead3bf230672d2` includes planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Both plans and runbooks match.

| File | SHA-256 |
|---|---|
| [Revised proposal](https://github.com/dowlingwong/Agent_paper_B/blob/7da6b322bbb866e3582bc17ae4742d1e236f1c91/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md) | `57d1443a186fc739d2adb3ab7def33c6f777a2575935a3660cc1ebf535fe0e81` |
| Reviewed proposal at base | `f538598bbedeb11298995e23944f7e90b27eafd7adfb8e5ccdc81712fed94617` |
| D.3 companion, unchanged | `20dcceb1f99314acdf1cfdbc78bd049dea62b560526e2cf15b9c5d64a16ae58e` |

The review abbreviates the old proposal digest with a different suffix. The full
base hash above is from the named Git blob and matches the Writer -11 report.
Verified the remote task tip and proposal digest in a separate checkout.
Diff checks passed. Removing the two additions reproduces the original word
sequence. Section 6 is byte-identical. Documentation only, no code suite.
Decided alone to apply one model across all rows even for partial count coverage,
so missing counts cannot change the comparison population. No imputation or
substitution of the actual dropped-line count. Refusals still stop the line.

## Unchanged manuscript

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch
`main` at `31a0483b0d455125d9d62ebbebf0e57942f878bd` matches `papers/manuscript`.
No manuscript changes on this design card. Clean local README builds using
`SOURCE_DATE_EPOCH=1797120000` and `FORCE_SOURCE_DATE=1` passed. Rendered
pages 8 and 9 show the conclusion and then the impact statement in all three.
Zero overfull boxes, undefined references or BibTeX warnings.

| Preview | Exit | Main / total pages | Underfull boxes | Local PDF SHA-256 |
|---|---:|---:|---:|---|
| Non-pass | 0 | 8 / 47 | 79 | `4492786a01bdd506c92f67f0678923a89ff82ec686b60706c2648fb232468dd6` |
| Pass | 0 | 8 / 47 | 76 | `4c1baf124f28c63ba23d787e80de165365d543dace020f4bf198caadec7f0c0e` |
| Statistical STOP | 0 | 8 / 43 | 77 | `5f38fb4e1986e4a46c1f37bf378bd8abbcaeaa6ca5b594e105c7fcf77ba3cd01` |

Gate unset. Retain placeholders for C1, noise floor, gate, held-out A4, D.3c,
proof, author disclosure and final style. Author item 7 and a new card precede
any D.3 display edits. No inventory, protected read, scoring, launch, retry,
release or main push. A tokenizer replay needs separate authorization.

## Next round

Writer has no running job. [Compute -12](https://github.com/dowlingwong/Agent_paper_B/blob/ed0bea10bf11876635a00059eb1ef8006853cd14/reports/20261213-12-batch-integration/README.md)
reports only the local suite `pb-compute-12-suite-20261213` running. Check its
comparison and Local -12 before joint review. Gate awaits Local -10 and review.
C1 awaits coordinator routing of Local -11 handoff `8ec46e23a` with execution
pin `63824c96` after Compute -07 stopped. Check the smoke signature, launch
checks and TASL-7 occupancy (last reported foreign PID `3123163`) with Compute.
Budget and Q2 decisions remain with the author. Refresh the queue after posting.

The assigned linked checkout could not write FETCH_HEAD. Used separate clean
clones with their own Git metadata under the two assigned roots. Preserve
`.writer-round-20261213-minors.Jyo8hcRk` in both roots and the research `-report` and manuscript
`-build` siblings during migration. The clones borrow their original object stores.
Existing edits and indices are intact.
