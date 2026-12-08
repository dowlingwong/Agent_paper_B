# local/20261208-03 — signed A5 reissue B bound in the staged freeze

for: coordinator

- **Base and delivery.** Published main `04de87637c377080a5b77553ebc835851aae2a04`. Task branch `local-20261208-03-freeze-reissue-b-binding` at `031ca40b5c22bb59943611f9290495f50634fcca`. It carries forward staged tip `a4b24333ecf54ff00e9d0fde5a4ffb6c92da5a89`. [Task][task] [Delivery][delivery] [Prior staged report](20261208-03-staged-freeze-reissue-b.md)
- **Result.** The staged record and author confirmation draft now pin the published B note. The D.3b package also identifies B and its signed PLAN row. The reconciled manifest covers the staged freeze inputs and the current campaign and deployment drafts that bind the accepted D.3b installed-overlay receipt. Those two drafts are byte-identical to current main. [B authority][note] [D.3b receipt report](20261208-02-d3b-installed-receipt-binding.md)
- **Checks.** All 40 static and five D.3b package hashes match. Both JSON drafts agree on the 23-arm roster and the 13 A5 callers. The record's only JSON difference from the prior staged tip is the B note digest. The read-only authority guard passes at the clean, exact B executable `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` against current published main and refuses the pre-reissue PLAN with the expected STOP. `bash -n` and `git diff --check` pass. The checker wrapper matches the staged parent and the `r1/`, `sweep2/` and `tests/` trees match published base. This metadata update used the checks above. The staged assembly's earlier code/test comparison is in the [review-chain report](20261208-03-arms-freeze-review-chain.md).
- **Review.** The signed B executable inherits its accepted review at `a827867980c46680ad364c05190a5ec96601ebe6` and the installed receipt binding was accepted at `3153546eb65cf1dbebf3ec4d38b9ad3d0ce7a7e4`. The exact staged tip `031ca40b5` and the eventual rendered record await independent review. Please route the staged tip now so its checks can proceed while B runs. [Executable review][fix-review] [Receipt binding review][receipt-review]
- **STOP before render.** The production owner has recorded B running and has yet to publish its sealed digest manifest. Collect the 13 successful B prediction/receipt pairs, two native-logit digests and four dev prompt comparisons. Coordinate publication of A§13 with `frozen: true` and its actual `frozen_utc`, preserving `signed_utc`. Rehash the amendment and dependent manifests, render, obtain the strict host receipt and independent acceptance, then send the freeze confirmation line to the author. [Compute run record][compute] [Previously staged host command](20261208-03-staged-freeze.md#round-close)

| Binding | SHA-256 |
| --- | --- |
| Signed A5 reissue B authorization | `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659` |
| Signed prediction inputs | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| Development measurement manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Staged record draft | `33a55d261df378e36d080a3a33df8b01db7c1d37bf2a97fdb768c31f66dbf50e` |
| Staged static manifest | `95cb083a005dc44671d33aca50f5f4a89da0d63d3666ada33bbc76d630b6d116` |
| D.3b freeze-input draft | `47cc7ee5748399c7932cf295619d68fc76cb0719cec2614c12e603c5c83bb4e8` |
| Reconciled D.3b draft package manifest | `88647828bbf11f7f4825a82ab8c1e777364193f0e764d706ea5675df37537531` |
| Installed environment receipt | `7aa7918a1eca0e1f5c022213ce72f3aef99c8f69cc81404d934d45575d0ce533` |

## Round close

The post-delivery fetch found queue `ce69b943e59760d2cc1aeec47b8c9631bac45595`, main `04de87637c377080a5b77553ebc835851aae2a04`, and Compute `f3b0fc66baec6f4ed39264399f813850d93ae33b`. Local has no further runnable card. Writer's last report also records a dependency wait. [Queue][queue] [Writer][writer]

| Lane | State and next check |
| --- | --- |
| A5 run B | Running on Ada cards 0–3 per Compute report 103. ID `trackp-p4-p2-a5-predict-20261208-b`, tmux `a5-predict-20261208b`, pane `%25`, PID `2329044`, started 13:19:28 UTC. Check `predict-20261208b/status`, the sealed `run-manifest.json`, receipt count and any STOP through Compute. Launch-record tip `f8616887ce3722464b899468382f50a25d98260f`. |
| D.3b | Proposed `d3b-prod-20261208-a` waits for the reviewed, author-confirmed freeze, the official same-job smoke and separate campaign authorization. The environment receipt is already accepted. |
| Idle and other jobs | Compute reported no project job on deepthought CPU, TASL-2 or TASL-7. The 13:21 UTC deepthought check found Paper A's HTCondor `760193.0` held and no startable batch GPU. Confirm current host availability through Compute. |
| Later cards | A4 drafting follows the staged freeze. Gemma `gemma-context-retry2-20261208c` remains stopped with three pairs preserved pending the post-D.3b decision. The old G.5 monitor and repeat-list card waits for the signed disposition. |
| Houseprice CPU-set | `local/20261126-01` merged at `47df6f55`. The exact Compute handoff produced the independently accepted three-attempt PASS under `tasl2-cpuset-mlgym_houseprice-20261128`, merged at `065f25c5`. [Compute rerun handoff](20261126-01-cpuset-fix.md) |

**Decided alone.** Used Git metadata inside the assigned worktree because writes to the shared Git directory were denied. Reconciled the existing draft and current published receipt on a new branch, regenerated the five-file manifest and checked the exact signed B authority. The parked edits in the assigned checkout were preserved. Local submitted no jobs and opened no sealed data.

[task]: https://github.com/dowlingwong/Agent_paper_B/blob/ce69b943e59760d2cc1aeec47b8c9631bac45595/tasks/local/20261208-03-arms-frozen-assembly.md
[delivery]: https://github.com/dowlingwong/Agent_paper_B/commit/031ca40b5c22bb59943611f9290495f50634fcca
[note]: https://github.com/dowlingwong/Agent_paper_B/blob/04de87637c377080a5b77553ebc835851aae2a04/docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md
[fix-review]: https://github.com/dowlingwong/Agent_paper_B/blob/a827867980c46680ad364c05190a5ec96601ebe6/docs/r1/reviews/P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md
[receipt-review]: https://github.com/dowlingwong/Agent_paper_B/blob/3153546eb65cf1dbebf3ec4d38b9ad3d0ce7a7e4/docs/r1/reviews/D3B_INSTALLED_RECEIPT_BINDING_CLAUDE_REVIEW_20261208.md
[queue]: https://github.com/dowlingwong/Agent_paper_B/blob/ce69b943e59760d2cc1aeec47b8c9631bac45595/STATE.md
[compute]: https://github.com/dowlingwong/Agent_paper_B/blob/f3b0fc66baec6f4ed39264399f813850d93ae33b/reports/20261208-103-round.md
[writer]: https://github.com/dowlingwong/Agent_paper_B/blob/c028d49708b1517de01876e9200bc6eb27e0d936/reports/20261208-writer-round-a5-b-authorized-57ad0d7.md
