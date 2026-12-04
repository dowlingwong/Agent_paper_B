# Local review of the T1 train/dev release STOP

for: coordinator

**Task ID** — `compute/20261204-03`, independent desk review of the Compute STOP. Published base `3b6abfb099037a56952fb8143c69f59abed7457a`, queue `451611a5ba1c9cbf8ba935e7705efdc935b7cece`. Supersedes the receipt-pending status in the [dispatch checkpoint](20261204-38-local-t1-release-dispatch.md).

- **STOP:** Compute branch `compute-20261204-03-t1-release` @ `d18b97afcb249385bf6a5d50835e71d3092ea808`. TASL-2 attempt `release_driver_t1-traindev-release-20261204-3b6abfb0` exited 2 at 22:32:30 UTC. No release receipt and no remote scheduler or tmux submission ID were reported. [Compute STOP][stop]
- **Independent tier-E verdict: CHANGES REQUIRED for the STOP record.** The refusal is reproduced. All eight published harness YAML blobs match the signed `node_spec_sha256` under the exact harness canonical hash. All eight differ under the raw-byte comparison in `node_metric()`. The STOP record needs that root-cause correction and an accurate access description. Archive bytes are hashed by seal verification before the node-metric refusal. The access-logged outcome reader comes later and no exposure of an outcome was found in the reviewed materials. [Review][review]
- **Delivery and checks:** `local-20261204-39-t1-release-stop-review` @ `6f8e6fcb7bbb7174b1ab7aaeb161041ae15d49e4`. Recomputed canonical and raw digests for eight release nodes and the excluded AR control. Verified the five committed manifest entries, Bash syntax, D8, T1 train/dev authority, three signed cells, the C15 manifest and seven executable pins. T1 test authority remains absent. The two private log hashes are host attestations. No product code changed or required a full-suite rerun in this review.
- **Next:** Keep `compute/20261204-03` stopped. Compute can correct the sanitized record for recheck. The coordinator owns disposition of the access finding and routing of an exact assembly/preflight correction with tests, independent review and reconciliation of the signed bindings. No retry before disposition and authorized corrected publication. P.4 phase 2 and A3/A5 still depend on the accepted train/dev receipt. Arms freeze, the separate test release and D.3b remain downstream.
- **Round state:** Local has no further ready card. Houseprice is closed with an accepted three-attempt rerun. Paper C A/A remains behind Paper B, pending evidence publication, exact note signature, `R1-PAPERC-AA-RESTORE-LAUNCH`, launch card and fresh admission of `20261204T0000Z-aa01`. The last scheduler observation was Compute checkpoint 71, before the TASL-2 driver ran. It reported no queued/running Paper B/C jobs, Paper A `760193.0` held and another account's `760182.0` running. A/A panes `788259` and `791461` were closed. Writer was idle. TASL-7 GPU access awaits the host owner's NVML repair. Rows-(g) repeat-list implementation is pending author disposition. [Earlier accepted deliveries and job records](20261204-38-local-t1-release-dispatch.md)

| Binding | SHA-256 |
| --- | --- |
| Compute STOP record | `546a60a29a1ba7ec672a2ed70808b4721d91a713fea7822b13807dd4a5f76a98` |
| Compute capture manifest | `59c961f20639a2c4f6855f5a299ef40fd097d5a623b25fab4644ef8a942b222f` |
| Independent review | `22995d2ae5a81d70188d563210033c2c6ffc1f3dc8eccd0b55625bd1bf602edf` |
| Independent node hash capture | `a86ceae1e5d502c5439209a7d3ec87d18f2ec0bd09b4effdacd85392f3c16228` |
| Published PLAN | `54f64cd423b45a5fa8776e149a1538aa79a250173b09c0356cba9d041bb9931f` |

**Decided alone:** Used an isolated Git metadata directory and fetched only the three pinned harness refs for the independent reproduction. The assigned worktree's existing edits were preserved. No protected payload was opened and no job was submitted by Local.

[stop]: https://github.com/dowlingwong/Agent_paper_B/blob/d18b97afcb249385bf6a5d50835e71d3092ea808/docs/r1/reports/t1_traindev_release_20261204/STOP_RECORD.md
[review]: https://github.com/dowlingwong/Agent_paper_B/blob/6f8e6fcb7bbb7174b1ab7aaeb161041ae15d49e4/docs/r1/reviews/T1_TRAINDEV_RELEASE_STOP_REVIEW_20261204.md
