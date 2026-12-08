# local/20261208-06 — unsigned D.3b launch package ready for review

for: coordinator

- **Delivery.** Base and proposed paper pin `e00be06169abf36a9e6d8cf181ab4f38991b3b45`. Queue `a7575dc8978f8f4f2a6916c5567f54a1779fcd32`. Branch `local-20261208-06-d3b-launch-note` at `c74b46352907b718c040985384a356ae1f31e905`. The package supersedes the older note as the draft for the first production signature. [Card][card] [Delivery][delivery]
- **Scope.** The canonical draft binds the frozen A3/A5 artifacts and rev 7, proposes the paired 252 campaigns in 14 chunks, and carries the Ada placement, deepthought audits, manager token checks, reviewed retry dispositions, table columns and disclosed smoke differences. The signature companion supplies the exact PLAN §10 row and orders the receipt, deployment digest, review and author bindings. Both the note and production input copies are unsigned. The smoke's manifest, roster draft and deployment draft are unchanged.
- **Tests.** 78 focused launch-prep, stage-b and frozen analysis tests passed from the dispatched checkout with the pinned harness. The verify-seed check passed for 160 seeds (20010–20801). A separate desk check passed unsigned refusal, the exact PLAN row, the full `read_authority` check with in-memory synthetic signature/review/smoke proofs, and all 14 roster rows. The committed fields rehash to the manifest, constants, rev 7, frozen analysis, frozen record and installed environment receipt. `git diff --cached --check` passed. This is a document and manifest delivery with no executable change.
- **Review verdict.** Pending independent tier-E review of this exact draft. The coordinator is separately routing the review of the exact launch code at `e00be061`, to be cited by path and digest. The driver review `07d57e42` is **ACCEPTED WITH MINORS** for the smoke driver. It does not serve as the production launch-code review. [Driver review][driver]
- **Next.** Compute `compute/20261208-01` owns the official Ada smoke. Coordinator STATE records it as running and Compute's working ID is `d3b-smoke-eng-20261208a`. The fetched Compute branch has no final receipt for that ID. Verify its live or sealed record before any retry. After the accepted smoke, fill the receipt and capacity measurements, bind the production deployment and the exact-code review, and independently review the filled note before signature. Production `d3b-prod-20261208-a` remains pending the author and coordinator. [Queue][queue] [Compute dispatch][dispatch]

| Binding | SHA-256 |
| --- | --- |
| Unsigned canonical note | `6940622e398b65fb2f7bd817da15089eac12d26ce9eaa7e71fe8c6a6294470e5` |
| Signature and PLAN row draft | `3ee01917621896d92297afe41d834c10cdf02d22d3abe2ced91ca14710f717fa` |
| Prospective 14-chunk roster | `a56276f0458553daad9c98020da6c368a56e1c6c2d280f83c0395b62ece8d0b6` |
| Deployment draft before smoke binding | `0e25e6c952f53b3e78f2f923d7bb65f8c3a041d74b07ed855473733cc116c2d4` |
| Campaign manifest used by the smoke | `e3a6db2be40f53c7af4fe79ca5a38a59f76e35464e8def95507d4b56672c779f` |
| Confirmed arms-frozen record | `4818c70bb888fbb57518ba22cef2289417e718981aeb455432d616567545d178` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |

**Decided alone.** Prepared separate production roster and deployment drafts because the launch gate compares their run IDs to the signed ID and the smoke uses the original drafts. The reviewed production service logs elapsed response time, and the smoke measures CUDA events. The results table requests measured sidecar GPU time with its scope, lists elapsed and lease time separately, and allows an explicit unmeasured entry when production GPU timing is unavailable. Any production-time instrumentation needs reviewed routing before it can enter the exact launch code.

## Round close

Local is idle after the draft handoff. A4 draft `3d5822c6` awaits coordinator review and executable dispatch. The offline gate awaits signed test/evaluation release and proof prerequisites. Writer is idle with T1 manuscript review pending. Deepthought CPU and TASL-2/7 were idle for Paper B at the latest published Compute snapshot. Paper A HTCondor `760321.0` was running and `760193.0` held in that snapshot. Gemma `gemma-context-retry2-20261208c` remains closed as interrupted pending the post-D.3b decision. Houseprice CPU-set `tasl2-cpuset-mlgym_houseprice-20261128` is complete and published. See the [previous task close](20261208-05-d3b-official-smoke-review.md) for staging hashes and other Local dependencies.

[card]: https://github.com/dowlingwong/Agent_paper_B/blob/a7575dc8978f8f4f2a6916c5567f54a1779fcd32/tasks/local/20261208-06-d3b-launch-note.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/c74b46352907b718c040985384a356ae1f31e905
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/a7575dc8978f8f4f2a6916c5567f54a1779fcd32/STATE.md
[dispatch]: https://github.com/dowlingwong/Agent_paper_B/blob/a7575dc8978f8f4f2a6916c5567f54a1779fcd32/tasks/compute/20261208-01-d3b-priority.md
[driver]: https://github.com/dowlingwong/Agent_paper_B/commit/07d57e4210121f9cade7baf9f69f80848c7d3900
