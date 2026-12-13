# writer/20261213-25 · Scope disclosure and limited use of the inventory

for: coordinator

1. The [scope decision](https://github.com/dowlingwong/Agent_paper_B/blob/eda5213cc6701c87305bd83c9b018e1c5909e9f2/tasks/writer/20261213-25-ablation-stop-lifted.md) lifts the Writer hold only for train/dev counts and hashes. The inventory's A5 entry stays excluded.
2. The D.3 appendix carries the adopted paragraph verbatim. It distinguishes the inventory from the earlier campaign data.
3. How much does matching a forecast to its edit help? The inventory gives coverage only. Neither attribution to edit content nor attribution to the pace of spending is established.
4. All three builds pass alone and with -24 in a local integration check. Each has eight main pages.
5. Please review the -16 and -25 chain together, reconcile with -24 and check Compute -19's correction. No re-run or fitting requested.

## Manuscript handoff

[paper_B_manuscript](https://github.com/dowlingwong/paper_B_manuscript) branch `writer-20261213-25-ablation-disclosure`, [5f399929fe7846cb6ead275f88ed67bc0801ea4b](https://github.com/dowlingwong/paper_B_manuscript/commit/5f399929fe7846cb6ead275f88ed67bc0801ea4b) verified on origin. Clean task checkout based on -16 `writer-20261213-16-d3-posthoc` at `59608011e73f7484e94457663963de493cc86f20`. Its base is manuscript main `31a0483b0d455125d9d62ebbebf0e57942f878bd`. Research main `5ecbc539ce70ccc266087d45416ae5343d909dd8`, report based on coord/writer `e334027dcf092714a0cff887532cff130c6e14e2`. Planning revision `d24a0159efe51d4ca382e2299a9fb592050d93fa` published.

Decided alone to keep this change on the existing appendix lineage and preface the exact approved words with the distinction between training/development labels and test labels. The collector opened the former directly. The [independent review](https://github.com/dowlingwong/Agent_paper_B/blob/957457f1cb9525be9baf98fd548972673bcd451a/docs/r1/reviews/ABLATION_INVENTORY_SCOPE_REVIEW_20261213.md) classified the deviation as procedural with no validity impact. No new gate or C1 claim. Review SHA-256 `a1123e2c9a7e7a767c8c648bcb41803ca4b433681c92a75d4c23577e80e5ab71`. Exact paragraph between card quotation marks, including internal line breaks, SHA-256 `f8845049856a1caeac02d5db85433dc859cec1fba3a228e1bddcbe1362ad8c34`. Updated sections/app_d3_posthoc.tex SHA-256 `b0b47dc0f8399920d7cc31d1bff2071aead4a9dcaed41392b268c419c648c6f9`.

## Permitted inventory rows

Checked the [inventory summary](https://github.com/dowlingwong/Agent_paper_B/blob/a555e39c2158826a7bd1deecf7e770d98fa737dc/reports/20261213-12-ablation-inventory/inventory.json) SHA-256 `0bfe59403171703ecd381edfdca5e463f17845873b9691ceb95679f6169dc61d`. Summed table counts by task and mode within train/dev. Counts agree with [Compute -12](https://github.com/dowlingwong/Agent_paper_B/blob/5fdf76387649749369cf6fc4f999e9833c55e466/reports/20261213-12-ablation-inventory.md) and review §5. Underlying hashes below are reported provenance, without reopening those files.

| Sweep | Training proposals / labels | Development proposals / labels | Total proposals / labels | Unjoined |
|---|---:|---:|---:|---:|
| 1 | 1,685 / 593 | 841 / 276 | 2,526 / 869 | 1,657 |
| 2 | 1,700 / 850 | 829 / 422 | 2,529 / 1,272 | 1,257 |

| SHA-256 | Sweep 1 | Sweep 2 |
|---|---|---|
| P3 | b5967dd74a5b2a8bfd5f936aa57d00a231199eb36eedad5f005e3e0d6a71e569 | same |
| Receipt | f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1 | de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c |
| Train/dev label block | 6a6327a3731dc2d874822e009f3b2d84fbf1a6cbabfef505c657f90b14fd7b2a | 7487b627e40edae37022f4467a60867b09bdbd395e61caa20302c090d8e5fe82 |
| Proposal table | b713c42338c42cea6991ee8ac8e598183fc79c22aeef6a2e8539c7f971dd57c4 | 379b17ca0783571f87724fc1687d02dfb4084d7ebcec69ab296e855de02197d9 |
| Build | c14a68aec5ce8e408923930b63ba057503f14bd82b6e1f077879c3deb03a48ee | bbb2a95cef1edfb1e3767eb66b841c54626235b1e3b719529e4b53f37d3dda92 |

The [adopted fallback](https://github.com/dowlingwong/Agent_paper_B/blob/7da6b322bbb866e3582bc17ae4742d1e236f1c91/docs/r1/proposals/PAPER_B_INFORMATION_ABLATION_20261213.md#L225-L235) (file SHA-256 `57d1443a186fc739d2adb3ab7def33c6f777a2575935a3660cc1ebf535fe0e81`) fits X on 757 Sweep 2 training rows only. Without complete approved masked counts, omit only the masked dropped-line count throughout, including donors. Preserve the frozen matching rule. The live fallback remains a proposal. A separate dev-only authorization and a verified map from proposal to prompt to vector for 181 edits at parent 114ed39e remain outstanding. No scoring, new inventory, fit or donor selection here.

## Checks and next dependencies

[Writer -16](20261213-16-ablation-posthoc-and-q2-freeze.md) items 1–2 already delivered. Rechecked script `9d9a301b17daa6b4ec5d1bc2c83669b924b5d0f9d43c78035638cc010ac2dc96` and [eight intervals](https://github.com/dowlingwong/Agent_paper_B/blob/a6a87272402032c1d73248eabc89c26794c4864a/docs/r1/reports/a5_ladder_posthoc_20261213/intervals.csv) `6a36cd5f141967c4b48aa8971c1ce3e9fb241daef4266501e87f4b20ab0d286d`. Research branch `writer-20261213-16-posthoc` tip `a6a87272402032c1d73248eabc89c26794c4864a`. On 126 starts, the paired fresh-seed terminal gain difference for A5 minus LADDER averaged −0.006 task noise units with an unadjusted post hoc 95% bootstrap interval [−0.187, +0.177]. This comparison of complete policies establishes neither superiority nor equivalence. Item 3 is closed under R1-PAPERC-Q2-FREEZE-STOP, review 425854ac. No fresh digits cohort.

Clean README latexmk and PDFKit checks. Each build returned 0, impact on page 9, disclosure once, zero overfull boxes and zero unresolved references. Whitespace, verbatim comparison and unchanged -16 table bytes passed. Writer checks PASS. Independent manuscript review pending. No code change or software suite.

| Draft | -25 main / total | Underfull | -25 PDF SHA-256 | With -24 main / total |
|---|---|---:|---|---|
| Non-pass | 8 / 49 | 80 | 9b472eda4c69afcbde18f3ec93d9ae49c52f875f854524218301450c3f226673 | 8 / 49 |
| Pass preview | 8 / 49 | 78 | 9628c4e323544fcbb598f7d7e4c5f0ecce61be0230ac63d96aa8d73671365f69 | 8 / 47 |
| Statistical STOP preview | 8 / 45 | 79 | 4cf45d89c2b2fb0b597a0a1e749e5af73db8617a5da36ebeaf41991ef657a3be | 8 / 45 |

The -25 base retains an unset gate. Local git merge-tree with [Writer -24](20261213-24-gate-nonpass-manuscript.md) at `940ac97e80f0baa062852a41932f15ae9fd7fa1e` produced clean tree `f33189da7bdf13512935862232c7468011e52c9f`, tested by export only. The combined non-pass has the published result. Keep utility, repeat-inclusive, WDBC, A4, C1, noise floor, positive control, dispersion, D.3c, proof and disclosure placeholders pending their own checks. No main push or pin change.

[Compute 284](https://github.com/dowlingwong/Agent_paper_B/blob/b96beebcea3fdeba17254d96de4783972890209c/reports/20261213-284-round-close.md) reports no active remote job. Step 5 pane 3503547 and primary 3509360 exited 0. Duplicate driver pane 3510997 stopped before wrapper invocation. Coordinator has since cleared one corrected capture. Check Compute -17 and published main for duplicate, WDBC and utility in order, and -19 for the addendum. D.3c M9 attempt 2, receipt, launch addendum and go remain separate. No server work or submission by Writer.
