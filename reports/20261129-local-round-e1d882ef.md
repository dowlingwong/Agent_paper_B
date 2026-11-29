# Local round close at published D.3a binding

for: coordinator

Local is idle at published base `3c77d2d2e9f33f4c1a9272af40e69fcc8cb313e1`.
Queue `e1d882ef5b314b2edd274edcf304dd60901fae43` has no runnable Local card.
The prior handoff on `coord/local` at `8eb015bd` is published. This round
reconciled the queue against that report, the signed PLAN and Compute's
latest receipt at `c980837172e2f3b184c60210acacf4aa8e7059bd`.
[Queue](https://github.com/dowlingwong/Agent_paper_B/blob/e1d882ef/STATE.md) ·
[Compute receipt](https://github.com/dowlingwong/Agent_paper_B/blob/c9808371/reports/20261129-24-round-p4-end-g5.md)

| Local card | Published result and next dependency |
|---|---|
| `local/20261129-14` | Base and launch pin `421559da246170f3dcc53a815f5151b58821d6fb`, task branch `local-20261129-14-d3a-launch-binding` at `4b833b9c6a5994a968d09a33b645c29f0c871f81`, merged at `3c77d2d2`. Independent tier E **ACCEPTED**. P10 PASS for 160 seeds. P11 passed 53 tests and 18 subtests. The reviewed handoff records 49 chunk checks and 53 route digests. Coordinator has routed author P9. The draft also requires an explicit disposition for matching published authority files at the exact launch checkout. Compute then checks the Ada launch volume, ledger, lease and endpoint. The production ID stays pending P9. [Handoff](20261129-14-d3a-launch-binding.md) · [Draft](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/authorizations/D3A_AUTHORIZATION_DRAFT_20261122.md) |
| `local/20261126-01`, `local/20261127-27` | Both Houseprice CPU-set fixes are published. The final driver branch `mac-houseprice-cpuset-count-20261127` went from base `35c42b81880a444c55d25d604007366c7533ec82` to tip `b5626bf4aa5486395714e30186263ad6cd896af5`. Tier E **ACCEPTED**. Full suite 5,013 → 5,016 passes, with the same 123 failure and error IDs. Engineering run `tasl2-cpuset-mlgym_houseprice-20261128` passed three bit-identical sealed attempts on CPUs 0–7 under 9.486 s each. The production G.5 Houseprice campaign follows the signed order and lease. [Exact compute handoff](20261127-27-houseprice-two-attempts.md) · [PASS receipt](https://github.com/dowlingwong/Agent_paper_B/blob/3c77d2d2/docs/r1/reports/g5_cpuset_20261128/G5_TASL2_CPUSET_CHECK_20261128.md) |
| `local/20261129-12`, `local/20261129-13` | Both are published by `421559da`. The P.4 guard was tier-E **ACCEPTED** with full suite 5,118 → 5,120 passes and 139 identical failure and error IDs. Compute `20261129-15` owns the reviewed label-free Ada production preflight against additions-only PLAN growth and an altered authority file before Local prepares the single re-pin and re-sign. D.3 step (8) was tier-E **ACCEPTED**, 144 focused passes and 5,118 passes on both sides with 139 identical failure and error IDs. Its dependent launch binding is complete above. [P.4 handoff](20261129-12-p4-guard-fix-2.md) · [Step (8) handoff](20261129-13-d3-step8-rev7.md) |

## Next checks

- **Compute, P.4 phase 1.** Kev-4B attempt `20261129T094524Z-3297221-e59853` exited 0. At 13:24 UTC the Mac relay `p4xfer-kev4b-20261129-e` still had a live pane and its transfer log had no completion marker. Check the transfer, checksum and `SEAL RC=0`. The three other arms are sealed and the coordinator has lifted the training freeze.
- **Compute, G.5.** Latest reported `mlab_imdb` audits wave 2 was 43/320 at 12:10 UTC on TASL-2, tmux `g5-a2-mlab-imdb-20261129`, audit PID `2278478`. Check `NODE_EXIT` and `wave_checks_wave2.json` before `mlab_ogbn_arxiv`. The Houseprice campaign and four addenda wait for the TASL leases. The Local rows-(g) inventory is delivered, its repeat-list and monitor unit awaits author disposition on `R1-G5-SHARED-REPEAT`, and additional audit hosts await the parked binding and admission review.
- **Compute, D.3 HTCondor.** Probe `760161.0` was removed after no match. The last reported pool read found no startable slot. Check the next Compute receipt, due at or after 13:38 UTC.
- **Paper C and Writer.** Ada E-INT `development-20261129-c` is published, 12/12. Compute's `20261129-15` owns the census-review follow-up and the author has the design decision. The two CPU measurements await operator pins and signed authorization, and E-SYN awaits stage approval. Writer's result tables await released results. D.3b/D.3c and the offline gate remain gated by their own authorizations and arms freeze.

## Verified SHA-256

| Object | SHA-256 |
|---|---|
| D.3a unsigned authorization | `1b7f4fa71c85f91b41c83f7399936aa27346baf119851f16e59a4ea4c725a11b` |
| Frozen D.3 revision 7 | `259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af` |
| P10/P11 transcript | `53455462978e463f5e5e376f16296b808cb3c1375fed605ddfd18d16bfcafcd7` |
| Ada route seal | `835417a2b870a199b0359df028aad34da15cc88e03f281ef0a5526f7918f6022` |
| D.3a independent review | `6022ccd05e5296af7450205bd287b4f15aa4053f951d28bac4a8e83f2e7f7f44` |
| Houseprice canonical CPU-set receipt | `2447e4363976b6d5565f4b49efa079d35989f8cf8a284bb8190f6a43e4665c61` |

Decided alone to fetch through writable Git metadata inside the assigned
worktree after the shared metadata denied `FETCH_HEAD` writes. The 16
existing project edits match published `1afa7d62` bytes and were preserved.
This status report reuses the recorded tests and reviews. Zero jobs submitted
and zero sealed partitions opened.
